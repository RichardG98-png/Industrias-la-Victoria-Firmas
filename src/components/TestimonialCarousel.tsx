import { useCallback, useEffect, useRef, useState, type TransitionEvent } from 'react';
import { ChevronLeft, ChevronRight, Star } from 'lucide-react';
import { fadeProps, useInViewAnimation } from '../hooks/useInViewAnimation';

interface Testimonial {
  quote: string;
  name: string;
  role: string;
  company: string;
  avatar: string;
}

const pexels = (id: number) =>
  `https://images.pexels.com/photos/${id}/pexels-photo-${id}.jpeg?auto=compress&cs=tinysrgb&w=128&h=128&fit=crop`;

const testimonials: Testimonial[] = [
  {
    quote:
      'With very little guidance team delivered designs that were consistently spot on. They understood our product faster than we expected and raised the bar on every screen.',
    name: 'Marcus Anderson',
    role: 'CEO',
    company: 'Data.storage',
    avatar: pexels(2379004),
  },
  {
    quote:
      'Viktor led the creation of our best fundraising deck to date! The narrative, the visuals, the pacing — investors kept bringing it up in follow-ups.',
    name: 'alexwu',
    role: 'Founder',
    company: 'Nexgate',
    avatar: pexels(1222271),
  },
  {
    quote:
      'Working with Viktor transformed our product vision. We went from a scattered roadmap to a clear, confident product our users immediately understood.',
    name: 'James Mitchell',
    role: 'VP Product',
    company: 'LaunchPad',
    avatar: pexels(220453),
  },
  {
    quote:
      'The design quality exceeded our expectations. Every detail was considered, and the team moved at a pace we didn’t think was possible.',
    name: 'Rachel Foster',
    role: 'Co-founder',
    company: 'Nexus Labs',
    avatar: pexels(774909),
  },
  {
    quote:
      'Incredible work from start to finish. Viktor and the crew became an extension of our team and shipped a brand we are genuinely proud of.',
    name: 'David Zhang',
    role: 'Head of Design',
    company: 'Paradigm Labs',
    avatar: pexels(1681010),
  },
];

const items = [...testimonials, ...testimonials, ...testimonials];
const N = testimonials.length;
const GAP = 24;
const TRANSITION = 'transform 0.8s cubic-bezier(0.4, 0, 0.2, 1)';

function QuoteMark() {
  return (
    <svg width="32" height="24" viewBox="0 0 32 24" fill="none" aria-hidden="true">
      <path
        d="M0 24V14.4C0 10.56 0.906667 7.28 2.72 4.56C4.58667 1.78667 7.36 0.266667 11.04 0V4.8C9.06667 5.17333 7.62667 6.10667 6.72 7.6C5.86667 9.04 5.44 10.72 5.44 12.64H11.36V24H0ZM18.4 24V14.4C18.4 10.56 19.3067 7.28 21.12 4.56C22.9867 1.78667 25.76 0.266667 29.44 0V4.8C27.4667 5.17333 26.0267 6.10667 25.12 7.6C24.2667 9.04 23.84 10.72 23.84 12.64H29.76V24H18.4Z"
        fill="#0D212C"
      />
    </svg>
  );
}

export default function TestimonialCarousel() {
  const { ref, isInView } = useInViewAnimation();
  const [index, setIndex] = useState(N); // start in the middle copy
  const [animate, setAnimate] = useState(true);
  const [paused, setPaused] = useState(false);
  const [cardWidth, setCardWidth] = useState(427.5);
  const busy = useRef(false);

  useEffect(() => {
    const measure = () => setCardWidth(window.innerWidth >= 768 ? 427.5 : window.innerWidth - 48);
    measure();
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, []);

  const go = useCallback((dir: 1 | -1) => {
    if (busy.current) return;
    busy.current = true;
    window.setTimeout(() => (busy.current = false), 900); // safety net if transitionend never fires
    setAnimate(true);
    setIndex((i) => i + dir);
  }, []);

  // After a slide finishes, silently jump back into the middle copy for an endless loop.
  const onTransitionEnd = (e: TransitionEvent<HTMLDivElement>) => {
    if (e.target !== e.currentTarget || e.propertyName !== 'transform') return;
    busy.current = false;
    if (index >= 2 * N || index < N) {
      setAnimate(false);
      setIndex((i) => (i >= 2 * N ? i - N : i + N));
    }
  };

  useEffect(() => {
    if (!animate) {
      const id = requestAnimationFrame(() => requestAnimationFrame(() => setAnimate(true)));
      return () => cancelAnimationFrame(id);
    }
  }, [animate]);

  useEffect(() => {
    if (paused) return;
    const id = window.setInterval(() => go(1), 3000);
    return () => window.clearInterval(id);
  }, [paused, go]);

  const offset = index * (cardWidth + GAP);

  return (
    <section ref={ref} className="w-full py-20">
      <div className="mx-auto max-w-[1200px] px-6">
        <div
          {...fadeProps(
            isInView,
            0.1,
            'flex flex-col gap-6 md:ml-auto md:max-w-4xl md:flex-row md:items-end md:justify-between',
          )}
        >
          <h2 className="text-[32px] leading-[1.1] tracking-tight text-[#0D212C] md:text-[40px] lg:text-[44px]">
            What <span className="font-mondwest">builders</span> say
          </h2>
          <div className="flex items-center gap-3">
            <div className="flex gap-0.5" aria-label="5 out of 5 stars">
              {Array.from({ length: 5 }).map((_, i) => (
                <Star key={i} className="h-5 w-5 fill-black text-black" />
              ))}
            </div>
            <span className="text-sm font-medium text-[#051A24]">Clutch 5/5</span>
          </div>
        </div>
      </div>

      <div
        {...fadeProps(isInView, 0.2, 'mt-12 overflow-hidden')}
        onMouseEnter={() => setPaused(true)}
        onMouseLeave={() => setPaused(false)}
      >
        <div className="px-6 md:pl-[max(24px,calc((100vw-1200px)/2+24px))]">
          <div
            className="flex py-6"
            style={{
              gap: GAP,
              transform: `translate3d(${-offset}px, 0, 0)`,
              transition: animate ? TRANSITION : 'none',
            }}
            onTransitionEnd={onTransitionEnd}
          >
            {items.map((t, i) => {
              const isPast = i < index;
              return (
                <article
                  key={i}
                  aria-hidden={i !== index}
                  className="flex shrink-0 flex-col justify-between rounded-[32px] bg-white px-6 py-8 shadow-[0_4px_16px_rgba(0,0,0,0.08)] md:rounded-[40px] md:pr-24 md:pl-10"
                  style={{
                    width: cardWidth,
                    opacity: isPast ? 0 : 1,
                    transform: isPast ? 'scale(0.9)' : 'scale(1)',
                    transition: animate ? 'opacity 0.6s ease, transform 0.8s cubic-bezier(0.4, 0, 0.2, 1)' : 'none',
                  }}
                >
                  <div>
                    <QuoteMark />
                    <p className="mt-6 text-base leading-relaxed text-[#0D212C]">{t.quote}</p>
                  </div>
                  <div className="mt-8 flex items-center gap-4">
                    <img src={t.avatar} alt={t.name} loading="lazy" className="h-12 w-12 rounded-full object-cover" />
                    <div>
                      <p className="text-sm font-semibold text-[#051A24]">{t.name}</p>
                      <p className="text-sm text-[#273C46]">
                        → {t.role}, {t.company}
                      </p>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        </div>
      </div>

      <div className="mx-auto mt-6 flex max-w-[1200px] gap-3 px-6">
        <button
          type="button"
          onClick={() => go(-1)}
          aria-label="Previous testimonial"
          className="flex h-12 w-12 items-center justify-center rounded-full border border-[#0D212C]/20 text-[#0D212C] transition hover:bg-[#0D212C]/5 active:scale-95"
        >
          <ChevronLeft className="h-5 w-5" />
        </button>
        <button
          type="button"
          onClick={() => go(1)}
          aria-label="Next testimonial"
          className="flex h-12 w-12 items-center justify-center rounded-full border border-[#0D212C]/20 text-[#0D212C] transition hover:bg-[#0D212C]/5 active:scale-95"
        >
          <ChevronRight className="h-5 w-5" />
        </button>
      </div>
    </section>
  );
}
