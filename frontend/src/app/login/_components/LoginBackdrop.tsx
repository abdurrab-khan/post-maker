import { cn } from "@/lib/utils";
import BranchGraph from "./BranchGraph";

type BranchSide = "left" | "right";

function BranchColumn({ side }: { side: BranchSide }) {
  const isRight = side === "right";
  const edge = isRight
    ? "right-5 sm:right-10 lg:right-14"
    : "left-5 sm:left-10 lg:left-14";

  return (
    <div className={cn("absolute inset-y-0 w-px", edge)}>
      <BranchGraph
        idPrefix={side}
        className={cn(
          "absolute inset-y-0 h-full w-auto",
          isRight ? "right-0 -scale-x-100" : "left-0"
        )}
      />
    </div>
  );
}

function LoginBackdrop() {
  return (
    <div
      aria-hidden="true"
      className="pointer-events-none fixed inset-0 -z-10 overflow-hidden"
    >
      {/* Dot-matrix canvas, fading out toward the viewport edges */}
      <div className="absolute inset-0 bg-dot-grid mask-[radial-gradient(ellipse_85%_70%_at_50%_45%,black_25%,transparent_100%)]" />

      {/* Git-commit branches fixed to the left and right edges, fading out
          beneath the header and footer bars */}
      <div className="absolute inset-0 mask-[linear-gradient(to_bottom,transparent_56px,black_132px,black_calc(100%_-_120px),transparent_calc(100%_-_36px))]">
        <BranchColumn side="left" />
        <BranchColumn side="right" />
      </div>
    </div>
  );
}

export default LoginBackdrop;
