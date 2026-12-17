import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium [&_svg]:size-3",
  {
    variants: {
      variant: {
        default: "border-transparent bg-primary text-primary-foreground",
        success: "border-transparent bg-leaf text-primary",
        secondary: "border-transparent bg-secondary/15 text-secondary",
        warning: "border-transparent bg-warning-soft text-[#8a5d0b]",
        critical: "border-transparent bg-critical-soft text-critical",
        muted: "border-transparent bg-muted text-muted-foreground",
        outline: "border-border text-foreground",
        demo: "border-warning/50 bg-warning-soft text-[#8a5d0b]",
      },
    },
    defaultVariants: { variant: "default" },
  },
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}

export { Badge, badgeVariants };
