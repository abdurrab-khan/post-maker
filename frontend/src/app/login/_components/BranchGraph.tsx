"use client";

import { motion, useReducedMotion } from "motion/react";
import { cn } from "@/lib/utils";

type BranchSide = "left" | "right";

const VIEWBOX_HEIGHT = 900;
const GRAPH_SCALE = 1.15;
// Local center of the branch graph (between the top and bottom commit nodes)
const GRAPH_LOCAL_CENTER_Y = 202.5;
// The right column sits slightly higher than the left, as in the reference
const SIDE_CENTER_Y: Record<BranchSide, number> = { left: 450, right: 422 };

const FLOW_DASH = 0.12;
const FLOW_DURATION = 4.8;
const MAIN_DASH = 0.1;
const MAIN_DURATION = 4.2;

function BranchGraph({
  idPrefix,
  className,
}: {
  idPrefix: BranchSide;
  className?: string;
}) {
  const shouldReduceMotion = useReducedMotion();
  const centerY = SIDE_CENTER_Y[idPrefix];

  // Branch geometry is authored in a 200x420 local space, then scaled and
  // centered inside the full-height 200x900 column.
  const tx = (x: number) => x * GRAPH_SCALE;
  const ty = (y: number) => centerY + (y - GRAPH_LOCAL_CENTER_Y) * GRAPH_SCALE;

  const xBranch = tx(78);
  const xDangling = tx(140);

  const yTop = ty(10);
  const yGreen = ty(100);
  const yDim = ty(214);
  const yBottom = ty(395);

  const forkControlY = ty(55);
  const verticalEndY = ty(305);
  const mergeControlY = ty(350);
  const splitY = ty(155);
  const danglingEndY = ty(268);

  const forkPath = `M0 ${yTop}C0 ${forkControlY} ${xBranch} ${forkControlY} ${xBranch} ${yGreen}`;
  const verticalPath = `M${xBranch} ${yGreen}V${verticalEndY}`;
  const mergePath = `M${xBranch} ${verticalEndY}C${xBranch} ${mergeControlY} 0 ${mergeControlY} 0 ${yBottom}`;

  // Runs through the branch, then continues down the main line to the bottom
  // edge of the viewport, where the mask fades it out.
  const branchFlowPath = `M0 ${yTop}C0 ${forkControlY} ${xBranch} ${forkControlY} ${xBranch} ${yGreen}V${verticalEndY}C${xBranch} ${mergeControlY} 0 ${mergeControlY} 0 ${yBottom}V${VIEWBOX_HEIGHT}`;
  const mainFlowPath = `M0 ${yTop}V${VIEWBOX_HEIGHT}`;

  const danglingPath = `M${xBranch} ${splitY}C${tx(118)} ${ty(162)} ${xDangling} ${ty(178)} ${xDangling} ${ty(215)}V${danglingEndY}`;

  const getLoopProps = (duration: number) =>
    shouldReduceMotion
      ? {}
      : {
          initial: { strokeDashoffset: 0 },
          animate: { strokeDashoffset: [0, -1] },
          transition: {
            duration,
            ease: "linear" as const,
            repeat: Infinity,
          },
        };

  return (
    <svg
      viewBox={`0 0 200 ${VIEWBOX_HEIGHT}`}
      fill="none"
      aria-hidden="true"
      className={cn("absolute aspect-200/900 overflow-visible", className)}
    >
      <defs>
        <linearGradient
          id={`${idPrefix}-main`}
          x1="0"
          y1="0"
          x2="0"
          y2={VIEWBOX_HEIGHT}
          gradientUnits="userSpaceOnUse"
        >
          <stop offset="0" stopColor="var(--outline)" stopOpacity="0" />
          <stop offset="0.12" stopColor="var(--outline)" stopOpacity="0.35" />
          <stop offset="0.88" stopColor="var(--outline)" stopOpacity="0.35" />
          <stop offset="1" stopColor="var(--outline)" stopOpacity="0" />
        </linearGradient>
        <linearGradient
          id={`${idPrefix}-flow`}
          x1="0"
          y1={yTop}
          x2="0"
          y2={yBottom}
          gradientUnits="userSpaceOnUse"
        >
          <stop offset="0" stopColor="var(--primary)" stopOpacity="0.55" />
          <stop offset="0.45" stopColor="var(--success)" stopOpacity="0.5" />
          <stop offset="1" stopColor="var(--primary)" stopOpacity="0.55" />
        </linearGradient>
        <linearGradient
          id={`${idPrefix}-dangling`}
          x1={xBranch}
          y1={splitY}
          x2={xDangling}
          y2={danglingEndY}
          gradientUnits="userSpaceOnUse"
        >
          <stop offset="0" stopColor="var(--outline)" stopOpacity="0.6" />
          <stop offset="0.6" stopColor="var(--outline)" stopOpacity="0.4" />
          <stop offset="1" stopColor="var(--outline)" stopOpacity="0" />
        </linearGradient>
        <linearGradient
          id={`${idPrefix}-fade`}
          x1="0"
          y1={VIEWBOX_HEIGHT * 0.78}
          x2="0"
          y2={VIEWBOX_HEIGHT}
          gradientUnits="userSpaceOnUse"
        >
          <stop offset="0" stopColor="white" />
          <stop offset="1" stopColor="black" />
        </linearGradient>
        <mask
          id={`${idPrefix}-flow-mask`}
          maskUnits="userSpaceOnUse"
          x="-40"
          y="0"
          width="240"
          height={VIEWBOX_HEIGHT}
        >
          <rect
            x="-40"
            y="0"
            width="240"
            height={VIEWBOX_HEIGHT}
            fill={`url(#${idPrefix}-fade)`}
          />
        </mask>
      </defs>

      {/* Main line, fading at the viewport edges */}
      <line
        x1="0"
        y1="0"
        x2="0"
        y2={VIEWBOX_HEIGHT}
        stroke={`url(#${idPrefix}-main)`}
        strokeWidth="1.2"
      />

      {/* Side branch: forks out of the main line, then merges back in */}
      <g
        stroke="var(--outline)"
        strokeWidth="1.5"
        strokeLinecap="round"
        opacity="0.55"
      >
        <path d={forkPath} />
        <path d={verticalPath} />
        <path d={mergePath} />
      </g>

      {/* Running colored lines to the end of the column, fading out there */}
      <g mask={`url(#${idPrefix}-flow-mask)`}>
        {/* Blue pulse running straight down the main line */}
        <motion.path
          d={mainFlowPath}
          stroke="var(--primary)"
          strokeWidth="1.25"
          strokeOpacity="0.55"
          strokeLinecap="round"
          pathLength={1}
          strokeDasharray={`${MAIN_DASH} ${1 - MAIN_DASH}`}
          {...getLoopProps(MAIN_DURATION)}
        />

        {/* Pulse that forks through the branch before rejoining the main line */}
        <motion.path
          d={branchFlowPath}
          stroke={`url(#${idPrefix}-flow)`}
          strokeWidth="1.25"
          strokeLinecap="round"
          strokeLinejoin="round"
          pathLength={1}
          strokeDasharray={`${FLOW_DASH} ${1 - FLOW_DASH}`}
          {...getLoopProps(FLOW_DURATION)}
        />
      </g>

      {/* Unmerged feature branch, fading out */}
      <path
        d={danglingPath}
        stroke={`url(#${idPrefix}-dangling)`}
        strokeWidth="1.5"
        strokeLinecap="round"
      />

      {/* Commit nodes */}
      <circle
        cx="0"
        cy={yTop}
        r="4.5"
        fill="var(--background)"
        stroke="var(--primary)"
        strokeOpacity="0.75"
        strokeWidth="1.5"
      />
      <circle
        cx={xBranch}
        cy={yGreen}
        r="4.5"
        fill="var(--background)"
        stroke="var(--success)"
        strokeOpacity="0.75"
        strokeWidth="1.5"
      />
      <circle
        cx={xBranch}
        cy={yDim}
        r="2.5"
        fill="var(--outline)"
        opacity="0.65"
      />
      <circle
        cx="0"
        cy={yBottom}
        r="4.5"
        fill="var(--background)"
        stroke="var(--primary)"
        strokeOpacity="0.75"
        strokeWidth="1.5"
      />
    </svg>
  );
}

export default BranchGraph;
