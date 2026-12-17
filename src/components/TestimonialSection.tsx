import { useEffect, useRef, useState } from 'react';
import { Quote } from 'lucide-react';
import { fadeProps, useInViewAnimation } from '../hooks/useInViewAnimation';

const PARALLAX_IMAGE =
  'https://images.higgs.ai/?default=1&output=webp&url=https%3A%2F%2Fd8j0ntlcm91z4.cloudfront.net%2Fuser_38xzZboKViGWJOttwIXH07lWA1P%2Fhf_20260330_103804_7aa5494f-4d5b-432e-9dc7-20715275f143.png&w=1280&q=85';

const MAX_OFFSET = 200;

const logos = [
  { name: 'Apple', width: 80 },
  { name: 'IDEO', width: 83 },
  { name: 'Polygon', width: 110 },
];

function ParallaxImage() {
  const wrapRef = useRef<HTMLDivElement>(null);
  const [offset, setOffset] = useState(0);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    let visible = false;
    let frame = 0;

    const update = () => {
      frame = 0;
      const rect = el.getBoundingClientRect();
      const vh = window.innerHeight;
      // progress: 0 when element top hits viewport bottom, 1 when its bottom leaves the top
      const progress = (vh - rect.top) / (vh + rect.height);
      const clamped = Math.min(1, Math.max(0, progress));
      // span of MAX_OFFSET px across the full pass, centred on 0
      setOffset((0.5 - clamped) * MAX_OFFSET);
    };

    const onScroll = () => {
      if (!visible || frame) return;
      frame = requestAnimationFrame(update);
    };

    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      if (visible) onScroll();
    });
    observer.observe(el);
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);

    return () => {
      observer.disconnect();
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
      if (frame) cancelAnimationFrame(frame);
    };
  }, []);

  return (
    <div ref={wrapRef} className="flex justify-center">
      <img
        src={PARALLAX_IMAGE}
        alt="Chris Halaska"
        loading="lazy"
        className="w-full max-w-xs rounded-2xl shadow-lg will-change-transform"
        style={{ transform: `translate3d(0, ${offset}px, 0)` }}
      />
    </div>
  );
}

export default function TestimonialSection() {
  const { ref, isInView } = useInViewAnimation();
  const f = (d: number, c = '') => fadeProps(isInView, d, c);

  return (
    <section ref={ref} className="mx-auto max-w-2xl px-6 py-12 text-center">
      <div {...f(0.1, 'mb-6 flex justify-center')}>
        <Quote className="h-6 w-6 text-slate-900" />
      </div>

      <blockquote {...f(0.2, 'text-[32px] leading-[1.1] tracking-tight text-[#0D212C] md:text-[40px] lg:text-[44px]')}>
        I left <span className="font-mondwest">Apple</span> to build the studio I always wanted to work with
      </blockquote>

      <p {...f(0.3, 'mt-6 text-sm italic text-[#273C46]')}>Viktor Oddy</p>

      <div {...f(0.4, 'mt-10 flex items-center justify-center gap-8')}>
        {logos.map((logo) => (
          <span
            key={logo.name}
            className="text-center font-medium text-slate-900"
            style={{ width: logo.width, fontSize: 24 }}
          >
            {logo.name}
          </span>
        ))}
      </div>

      <div {...f(0.5, 'mt-16 py-24')}>
        <ParallaxImage />
      </div>
    </section>
  );
}
