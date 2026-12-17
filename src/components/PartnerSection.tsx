import { useCallback, useEffect, useRef, useState, type MouseEvent } from 'react';
import Button from './Button';
import { BOOK_URL, MARQUEE_IMAGES } from '../constants';
import { fadeProps, useInViewAnimation } from '../hooks/useInViewAnimation';

interface Trail {
  id: number;
  x: number;
  y: number;
  rotation: number;
  src: string;
  born: number;
}

const LIFETIME = 1000;
const SPAWN_INTERVAL = 80;

export default function PartnerSection() {
  const { ref, isInView } = useInViewAnimation<HTMLElement>();
  const containerRef = useRef<HTMLDivElement>(null);
  const [trails, setTrails] = useState<Trail[]>([]);
  const trailsRef = useRef<Trail[]>([]);
  const lastSpawn = useRef(0);
  const nextId = useRef(0);
  const imgIndex = useRef(0);
  const frame = useRef(0);

  // Prune expired thumbnails on each animation frame while any are alive.
  const prune = useCallback(() => {
    const now = performance.now();
    const alive = trailsRef.current.filter((t) => now - t.born < LIFETIME);
    if (alive.length !== trailsRef.current.length) {
      trailsRef.current = alive;
      setTrails(alive);
    }
    frame.current = alive.length ? requestAnimationFrame(prune) : 0;
  }, []);

  useEffect(() => () => cancelAnimationFrame(frame.current), []);

  const onMouseMove = (e: MouseEvent<HTMLDivElement>) => {
    const now = performance.now();
    if (now - lastSpawn.current < SPAWN_INTERVAL) return;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    lastSpawn.current = now;

    const rect = containerRef.current!.getBoundingClientRect();
    const trail: Trail = {
      id: nextId.current++,
      x: e.clientX - rect.left,
      y: e.clientY - rect.top,
      rotation: Math.random() * 20 - 10,
      src: MARQUEE_IMAGES[imgIndex.current++ % MARQUEE_IMAGES.length],
      born: now,
    };
    trailsRef.current = [...trailsRef.current, trail];
    setTrails(trailsRef.current);
    if (!frame.current) frame.current = requestAnimationFrame(prune);
  };

  return (
    <section ref={ref} className="w-full px-6 py-12">
      <div
        ref={containerRef}
        onMouseMove={onMouseMove}
        className="relative mx-auto max-w-7xl overflow-hidden rounded-[40px] bg-white py-48 shadow-[0_0_0_0.5px_rgba(0,0,0,0.05),0_4px_30px_rgba(0,0,0,0.06)]"
      >
        {trails.map((t) => (
          <TrailImage key={t.id} trail={t} />
        ))}

        <div className="relative z-10 flex flex-col items-center px-6 text-center">
          <h2
            {...fadeProps(
              isInView,
              0.1,
              'font-mondwest mb-12 text-[48px] leading-none text-[#0D212C] md:text-[64px] lg:text-[80px]',
            )}
          >
            Partner with us
          </h2>
          <div {...fadeProps(isInView, 0.2)}>
            <Button variant="primary" href={BOOK_URL} className="py-2 pr-7 pl-2">
              <img
                src="https://images.pexels.com/photos/415829/pexels-photo-415829.jpeg?auto=compress&cs=tinysrgb&w=96&h=96&fit=crop"
                alt=""
                className="h-10 w-10 rounded-full object-cover"
              />
              Start chat with Viktor
            </Button>
          </div>
        </div>
      </div>
    </section>
  );
}

function TrailImage({ trail }: { trail: Trail }) {
  const [leaving, setLeaving] = useState(false);

  useEffect(() => {
    const id = requestAnimationFrame(() => requestAnimationFrame(() => setLeaving(true)));
    return () => cancelAnimationFrame(id);
  }, []);

  return (
    <img
      src={trail.src}
      alt=""
      aria-hidden="true"
      className="pointer-events-none absolute w-40 rounded-xl shadow-lg md:w-48"
      style={{
        left: trail.x,
        top: trail.y,
        transform: `translate(-50%, -50%) rotate(${trail.rotation}deg) scale(${leaving ? 0.6 : 1})`,
        opacity: leaving ? 0 : 1,
        transition: `opacity ${LIFETIME}ms ease-out, transform ${LIFETIME}ms ease-out`,
      }}
    />
  );
}
