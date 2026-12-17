import Button from './components/Button';
import TestimonialSection from './components/TestimonialSection';
import PricingSection from './components/PricingSection';
import TestimonialCarousel from './components/TestimonialCarousel';
import ProjectsSection from './components/ProjectsSection';
import PartnerSection from './components/PartnerSection';
import Footer from './components/Footer';
import CopyrightBar from './components/CopyrightBar';
import BottomNav from './components/BottomNav';
import { fadeProps, useInViewAnimation } from './hooks/useInViewAnimation';
import { BOOK_URL, MARQUEE_IMAGES } from './constants';

function Hero() {
  const { ref, isInView } = useInViewAnimation();
  const f = (d: number, c = '') => fadeProps(isInView, d, c);

  return (
    <section ref={ref} className="mx-auto max-w-[440px] px-6 pt-12 md:pt-16">
      <div {...f(0.1)}>
        <h2 className="font-mondwest mb-4 text-[32px] font-semibold tracking-tight text-[#051A24] md:text-[40px] lg:text-[44px]">
          Viktor Oddy
        </h2>
      </div>

      <p {...f(0.2, 'mb-2 font-mono text-xs text-[#051A24] md:text-sm')}>
        The creative studio of Viktor Oddy
      </p>

      <h1
        {...f(0.3, 'whitespace-nowrap text-[32px] leading-[1.1] tracking-tight text-[#0D212C] md:text-[40px] lg:text-[44px]')}
      >
        Build the <span className="font-mondwest">next wave</span>,
        <br />
        the <span className="font-mondwest">bold way.</span>
      </h1>

      <div
        {...f(0.4, 'mt-5 flex flex-col gap-6 text-sm leading-relaxed text-[#051A24] md:mt-6 md:text-base')}
      >
        <p>
          I spent seven years at Apple crafting products used by over a billion people. I founded Vortex Studio to
          bring that same level of thinking to innovators shaping what comes next.
        </p>
        <p>
          The studio is deliberately small. I guide the creative vision on every project, backed by a veteran design
          crew that moves fast without cutting corners.
        </p>
        <p>Projects start at $5,000 per month.</p>
      </div>

      <div {...f(0.5, 'mt-5 flex flex-col gap-3 sm:flex-row md:mt-6 md:gap-4')}>
        <Button variant="primary" href={BOOK_URL}>
          Start a chat
        </Button>
        <Button variant="secondary" href="#work">
          View projects
        </Button>
      </div>
    </section>
  );
}

function Marquee() {
  const images = [...MARQUEE_IMAGES, ...MARQUEE_IMAGES];
  return (
    <section className="mt-16 mb-16 w-full overflow-hidden md:mt-20" aria-label="Selected work reel">
      <div className="animate-marquee flex py-4">
        {images.map((src, i) => (
          <img
            key={i}
            src={src}
            alt=""
            aria-hidden={i >= MARQUEE_IMAGES.length}
            loading={i < 4 ? 'eager' : 'lazy'}
            className="mx-3 h-[280px] w-auto shrink-0 rounded-2xl object-cover shadow-lg md:h-[500px]"
          />
        ))}
      </div>
    </section>
  );
}

export default function App() {
  return (
    <div className="min-h-screen overflow-x-hidden bg-white pb-28">
      <Hero />
      <Marquee />
      <TestimonialSection />
      <PricingSection />
      <TestimonialCarousel />
      <ProjectsSection />
      <PartnerSection />
      <Footer />
      <CopyrightBar />
      <BottomNav />
    </div>
  );
}
