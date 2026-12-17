import { useEffect, useRef, useState } from 'react';

export function useInViewAnimation<T extends HTMLElement = HTMLDivElement>(threshold = 0.1) {
  const ref = useRef<T>(null);
  const [isInView, setIsInView] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setIsInView(true);
          observer.disconnect();
        }
      },
      { threshold },
    );
    observer.observe(el);
    return () => observer.disconnect();
  }, [threshold]);

  return { ref, isInView };
}

/** Helper: class + style for a staggered fade-in-up child. */
export function fadeProps(isInView: boolean, delay: number, className = '') {
  return {
    className: `${isInView ? 'animate-fade-in-up' : 'opacity-0'} ${className}`.trim(),
    style: { animationDelay: `${delay}s` },
  };
}
