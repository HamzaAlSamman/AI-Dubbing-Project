import { Icon } from '../Shell';

const NAMES = ['بياناتك', 'التعليمات', 'التدريب', 'التقييم'];
export default function Steps({ at }) {
  return (
    <ol className="steps" aria-label="مراحل المشاركة">
      {NAMES.map((n, i) => (
        <li key={n} className={i < at ? 'past' : i === at ? 'now' : ''} aria-current={i === at ? 'step' : undefined}>
          <span className="dot">{i < at ? <Icon name="check" size={16} /> : i + 1}</span><span className="name">{n}</span>
        </li>
      ))}
    </ol>
  );
}
