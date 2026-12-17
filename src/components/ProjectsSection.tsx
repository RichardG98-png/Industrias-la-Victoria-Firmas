import { useInViewAnimation } from '../hooks/useInViewAnimation';

const projects = [
  {
    name: 'evr',
    description: 'From idea to millions raised for a web3 AI product',
    image: 'https://motionsites.ai/assets/hero-evr-ventures-preview-DZxeVFEX.gif',
  },
  {
    name: 'Automation Machines',
    description: 'Streamlining industrial automation processes',
    image: 'https://motionsites.ai/assets/hero-automation-machines-preview-DlTveRIN.gif',
  },
  {
    name: 'xPortfolio',
    description: 'Modern portfolio management platform',
    image: 'https://motionsites.ai/assets/hero-xportfolio-preview-D4A8maiC.gif',
  },
];

function ProjectItem({ name, description, image }: (typeof projects)[number]) {
  const { ref, isInView } = useInViewAnimation();
  const anim = isInView ? 'animate-fade-in-up' : 'opacity-0';

  return (
    <article ref={ref} className="flex flex-col gap-6">
      <div className={`ml-20 md:ml-28 ${anim}`} style={{ animationDelay: '0.1s' }}>
        <h3 className="font-mondwest text-2xl font-semibold text-[#051A24] md:text-3xl">{name}</h3>
        <p className="mt-1 text-sm text-[#051A24]/70 md:text-base">{description}</p>
      </div>
      <img
        src={image}
        alt={`${name} project preview`}
        loading="lazy"
        className={`w-full rounded-2xl object-cover shadow-lg ${anim}`}
        style={{ animationDelay: '0.2s' }}
      />
    </article>
  );
}

export default function ProjectsSection() {
  return (
    <section id="work" className="mx-auto max-w-[1200px] px-6 py-12">
      <div className="flex flex-col gap-16 md:gap-20">
        {projects.map((p) => (
          <ProjectItem key={p.name} {...p} />
        ))}
      </div>
    </section>
  );
}
