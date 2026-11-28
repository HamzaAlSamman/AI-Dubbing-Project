"""Claude (paid API) client: spending cap, cost ledger, typed failures. Offline: a fake SDK client, no key,
no network."""
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path

TR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TR))


class _FakeMessages:
    def __init__(self, replies):
        self.replies, self.calls, self.kwargs = list(replies), 0, []

    def create(self, **kw):
        self.calls += 1
        self.kwargs.append(kw)
        r = self.replies.pop(0) if self.replies else ('{"fit": "نص", "short": "نص"}', 'end_turn')
        if isinstance(r, Exception):
            raise r
        text, stop = r
        return types.SimpleNamespace(
            stop_reason=stop, stop_details=types.SimpleNamespace(category='cyber') if stop == 'refusal' else None,
            content=[types.SimpleNamespace(type='thinking', thinking=''),
                     types.SimpleNamespace(type='text', text=text)],
            usage=types.SimpleNamespace(input_tokens=1000, output_tokens=200, cache_creation_input_tokens=None,
                                        cache_read_input_tokens=0))


class ClaudeClientTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ledger = Path(self.tmp.name) / 'spend_claude-haiku-5-5.json'

    def tearDown(self):
        self.tmp.cleanup()

    def _client(self, replies=(), cap=2.0, **kw):
        from dubbing_translation.generators import LLMClient, SpendBudget
        c = LLMClient('anthropic', 'claude-haiku-5-5', min_interval_s=0, spend=SpendBudget(cap, self.ledger),
                      transient_sleep_s=0, **kw)
        c._client = types.SimpleNamespace(messages=_FakeMessages(replies))
        return c

    def test_paid_provider_needs_a_cap_and_a_known_price(self):
        from dubbing_translation.generators import LLMClient, SpendBudget
        with self.assertRaises(ValueError):
            LLMClient('anthropic', 'claude-haiku-5-5')
        with self.assertRaises(ValueError):
            LLMClient('anthropic', 'claude-unknown', spend=SpendBudget(2, self.ledger))

    def test_cost_is_charged_and_kept_across_runs(self):
        c = self._client()
        self.assertEqual(c.chat_json('system', 'user'), {'fit': 'نص', 'short': 'نص'})
        d = json.loads(self.ledger.read_text(encoding='utf-8'))
        self.assertAlmostEqual(d['spent_usd'], (1000 * 0.10 + 200 * 0.50) / 1e6)
        self.assertEqual((d['requests'], d['input_tokens'], d['output_tokens']), (1, 1000, 200))
        c2 = self._client()                                               # a new run reads the same ledger
        self.assertAlmostEqual(c2.spend.spent, d['spent_usd'])

    def test_request_is_not_sent_when_it_could_pass_the_cap(self):
        from dubbing_translation.generators import QuotaExhausted, SpendLimitReached
        c = self._client(cap=0.0015)                                      # below one worst-case request
        with self.assertRaises(SpendLimitReached):
            c.chat_json('system', 'user')
        self.assertEqual(c._client.messages.calls, 0)                     # nothing sent, nothing spent
        self.assertFalse(self.ledger.exists())
        self.assertTrue(issubclass(SpendLimitReached, QuotaExhausted))   # the pipeline stops cleanly

    def test_the_cap_stops_a_run_part_way(self):
        from dubbing_translation.generators import SpendLimitReached
        c = self._client(cap=0.0021)                                      # room for one worst case only
        c.chat_json('s', 'u')
        with self.assertRaises(SpendLimitReached):
            c.chat_json('s', 'u')
        self.assertEqual(c._client.messages.calls, 1)
        self.assertLessEqual(c.spend.spent, 0.0021)

    def test_request_shape_for_haiku_5_5(self):
        c = self._client()
        c.chat_json('the system', 'the user')
        kw = c._client.messages.kwargs[0]
        self.assertEqual(kw['model'], 'claude-haiku-5-5')
        self.assertEqual(kw['system'], 'the system')
        self.assertEqual(kw['messages'], [{'role': 'user', 'content': 'the user'}])
        self.assertEqual(kw['output_config'], {'effort': 'low'})
        for banned in ('temperature', 'top_p', 'top_k'):                 # 400 on Claude Haiku 5.5
            self.assertNotIn(banned, kw)

    def test_text_is_read_by_block_type_not_position(self):
        c = self._client([('{"fit": "أ"}', 'end_turn')])
        self.assertEqual(c.chat_json('s', 'u'), {'fit': 'أ'})            # a thinking block comes first

    def test_refusal_is_a_permanent_error_and_still_charged(self):
        from dubbing_translation.generators import PermanentLLMError
        c = self._client([('', 'refusal')])
        with self.assertRaises(PermanentLLMError):
            c.chat_json('s', 'u')
        self.assertEqual(c._client.messages.calls, 1)
        self.assertEqual(json.loads(self.ledger.read_text(encoding='utf-8'))['requests'], 1)

    def test_typed_failures(self):
        from dubbing_translation.generators import (AuthenticationError, InvalidLLMOutput, QuotaExhausted,
                                                    TransientLLMError)

        class AuthErr(Exception):
            pass
        AuthErr.__name__ = 'AuthenticationError'
        c = self._client([AuthErr('Error code: 401 - invalid x-api-key')])
        with self.assertRaises(AuthenticationError):
            c.chat_json('s', 'u')
        c = self._client([ValueError('Error code: 400 - Your credit balance is too low')])
        with self.assertRaises(QuotaExhausted):
            c.chat_json('s', 'u')

        class Overloaded(Exception):
            pass
        Overloaded.__name__ = 'OverloadedError'
        c = self._client([Overloaded('Error code: 529 overloaded')] * 5, max_attempts=3)
        with self.assertRaises(TransientLLMError):
            c.chat_json('s', 'u')
        self.assertEqual(c._client.messages.calls, 3)
        c = self._client([('not json', 'end_turn')] * 3)
        with self.assertRaises(InvalidLLMOutput):
            c.chat_json('s', 'u')

    def test_missing_key_is_an_authentication_error(self):
        from dubbing_translation.generators import AuthenticationError, LLMClient, SpendBudget
        saved = os.environ.pop('ANTHROPIC_API_KEY', None)
        try:
            c = LLMClient('anthropic', 'claude-haiku-5-5', spend=SpendBudget(2, self.ledger))
            with self.assertRaises(AuthenticationError):
                c._anthropic()
        finally:
            if saved is not None:
                os.environ['ANTHROPIC_API_KEY'] = saved

    def test_generator_name_matches_the_scoring_script(self):
        from dubbing_translation.generators import IsometricLLM
        gen = IsometricLLM(self._client())
        self.assertEqual(gen.name, 'anthropic__claude-haiku-5-5__isometric_v1')
        src = (TR / 'kaggle' / 'wmt24pp_scoring' / 'score_reference.py').read_text(encoding='utf-8')
        self.assertIn(f"'{gen.name}.jsonl'", src)

    def test_estimate_sends_nothing(self):
        import io
        from contextlib import redirect_stdout
        sys.path.insert(0, str(TR / 'tools'))
        import gen_wmt_api
        data = Path(self.tmp.name) / 'wmt.jsonl'
        rows = [{'segment_id': i, 'domain': 'speech', 'source': 'So we take the values here.',
                 'original_target': 'إذن نأخذ القيم هنا.', 'document_id': 'd'} for i in range(3)]
        data.write_text('\n'.join(json.dumps(r) for r in rows), encoding='utf-8')
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = gen_wmt_api.main([str(data), str(Path(self.tmp.name) / 'out'), '--estimate'])
        self.assertEqual(rc, 0)
        self.assertIn('3 of 3 segments to generate', buf.getvalue())
        self.assertFalse((Path(self.tmp.name) / 'out' / 'spend_claude-haiku-5-5.json').exists())


if __name__ == '__main__':
    unittest.main()
