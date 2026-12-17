import type { AnchorHTMLAttributes, ReactNode } from 'react';
import { PRIMARY_SHADOW } from '../constants';

type Variant = 'primary' | 'secondary' | 'tertiary';

interface ButtonProps extends AnchorHTMLAttributes<HTMLAnchorElement> {
  variant?: Variant;
  children: ReactNode;
}

const base =
  'inline-flex items-center justify-center gap-3 rounded-full px-7 py-3 text-sm md:text-base font-medium whitespace-nowrap transition-all duration-200 hover:-translate-y-px active:translate-y-0 active:scale-[0.98] cursor-pointer';

const variants: Record<Variant, string> = {
  primary: `bg-[#051A24] text-white ${PRIMARY_SHADOW} hover:bg-[#0D212C]`,
  secondary:
    'bg-white text-[#051A24] border-0 shadow-[0_0_0_0.5px_rgba(0,0,0,0.05),0_4px_30px_rgba(0,0,0,0.08)] hover:shadow-[0_0_0_0.5px_rgba(0,0,0,0.08),0_6px_30px_rgba(0,0,0,0.12)]',
  tertiary:
    'bg-white text-[#051A24] shadow-[0_0_0_0.5px_rgba(0,0,0,0.05),0_4px_30px_rgba(0,0,0,0.08),0_1px_2px_0_rgba(5,26,36,0.1),0_4px_4px_0_rgba(5,26,36,0.09)] hover:shadow-[0_0_0_0.5px_rgba(0,0,0,0.08),0_6px_30px_rgba(0,0,0,0.12),0_1px_2px_0_rgba(5,26,36,0.1),0_4px_4px_0_rgba(5,26,36,0.09)]',
};

export default function Button({ variant = 'primary', className = '', children, href = '#', ...rest }: ButtonProps) {
  return (
    <a href={href} className={`${base} ${variants[variant]} ${className}`} {...rest}>
      {children}
    </a>
  );
}
