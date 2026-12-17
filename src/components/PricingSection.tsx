import Button from './Button';
import { BOOK_URL } from '../constants';
import { fadeProps, useInViewAnimation } from '../hooks/useInViewAnimation';

export default function PricingSection() {
  const { ref, isInView } = useInViewAnimation();

  return (
    <section id="services" ref={ref} className="w-full px-6 py-12">
      <div className="mx-auto flex max-w-[1200px] md:justify-end">
      <div className="grid w-full grid-cols-1 gap-8 md:max-w-4xl md:grid-cols-2">
        {/* Dark card */}
        <div
          {...fadeProps(
            isInView,
            0.1,
            'rounded-[40px] bg-[#051A24] pt-3 pr-10 pb-10 pl-10 shadow-[inset_0_2px_12px_0_rgba(255,255,255,0.12)] md:pr-24',
          )}
        >
          <div className="pt-8">
            <h3 className="text-[22px] font-medium text-[#F6FCFF]">Monthly Partnership</h3>
            <p className="mt-3 text-sm leading-relaxed text-[#E0EBF0] md:text-base">
              A dedicated creative design team.
              <br />
              You work directly with Viktor.
            </p>
            <div className="mt-8">
              <p className="text-2xl text-[#F6FCFF]">$5,000</p>
              <p className="text-sm text-[#E0EBF0]">Monthly</p>
            </div>
            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Button variant="primary" href={BOOK_URL} className="bg-[#0D2A38]!">
                Start a chat
              </Button>
              <Button variant="secondary" href={BOOK_URL}>
                How it works
              </Button>
            </div>
          </div>
        </div>

        {/* Light card */}
        <div
          {...fadeProps(
            isInView,
            0.2,
            'rounded-[40px] bg-white pt-3 pr-10 pb-10 pl-10 shadow-[0_4px_16px_rgba(0,0,0,0.08)] md:pr-24',
          )}
        >
          <div className="pt-8">
            <h3 className="text-[22px] font-medium text-[#0D212C]">Custom Project</h3>
            <p className="mt-3 text-sm leading-relaxed text-[#273C46] md:text-base">
              Fixed scope, fixed timeline.
              <br />
              Same team, same standards.
            </p>
            <div className="mt-8">
              <p className="text-2xl text-[#0D212C]">$5,000</p>
              <p className="text-sm text-[#273C46]">Minimum</p>
            </div>
            <div className="mt-8 flex">
              <Button variant="tertiary" href={BOOK_URL}>
                Start a chat
              </Button>
            </div>
          </div>
        </div>
      </div>
      </div>
    </section>
  );
}
