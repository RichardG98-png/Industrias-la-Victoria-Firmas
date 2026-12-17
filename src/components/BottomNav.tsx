import Button from './Button';
import { BOOK_URL } from '../constants';

export default function BottomNav() {
  return (
    <nav
      aria-label="Quick actions"
      className="fixed bottom-6 left-1/2 z-50 flex -translate-x-1/2 items-center gap-6 rounded-full bg-white px-8 py-2 shadow-[0_0_0_0.5px_rgba(0,0,0,0.06),0_1px_2px_0_rgba(5,26,36,0.08),0_4px_8px_0_rgba(5,26,36,0.06),0_12px_24px_0_rgba(5,26,36,0.06),0_24px_48px_0_rgba(5,26,36,0.04)]"
    >
      <a href="#" aria-label="Back to top" className="font-mondwest text-2xl font-semibold text-[#051A24]">
        V
      </a>
      <Button variant="primary" href={BOOK_URL}>
        Start a chat
      </Button>
    </nav>
  );
}
