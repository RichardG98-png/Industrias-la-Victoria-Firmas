import { ArrowUpRight } from 'lucide-react';
import Button from './Button';
import { BOOK_URL } from '../constants';
import { fadeProps, useInViewAnimation } from '../hooks/useInViewAnimation';

const linkClass = 'text-base text-[#051A24] transition-opacity hover:opacity-70';

export default function Footer() {
  const { ref, isInView } = useInViewAnimation<HTMLElement>();

  return (
    <footer id="about" ref={ref} className="mx-auto w-full max-w-[1200px] px-6 py-12">
      <div {...fadeProps(isInView, 0.1, 'flex flex-col gap-10 md:flex-row md:items-start md:justify-between')}>
        <div>
          <Button variant="primary" href={BOOK_URL}>
            Start a chat
          </Button>
        </div>
        <div className="flex items-start gap-8 md:gap-12">
          <ArrowUpRight className="h-5 w-5 text-[#051A24]" aria-hidden="true" />
          <nav className="flex flex-col gap-2" aria-label="Site">
            <a href="#services" className={linkClass}>Services</a>
            <a href="#work" className={linkClass}>Work</a>
            <a href="#about" className={linkClass}>About</a>
          </nav>
          <nav className="flex flex-col gap-2" aria-label="Social">
            <a href="https://x.com" target="_blank" rel="noopener noreferrer" className={linkClass}>x.com</a>
            <a href="https://www.linkedin.com" target="_blank" rel="noopener noreferrer" className={linkClass}>LinkedIn</a>
          </nav>
        </div>
      </div>
    </footer>
  );
}
