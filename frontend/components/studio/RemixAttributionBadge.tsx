'use client';

import React from 'react';
import Link from 'next/link';
import { Sparkles } from 'lucide-react';

interface RemixAttributionBadgeProps {
  originalPostId: number;
  originalAuthorName: string;
  depth?: number;
  className?: string;
}

export default function RemixAttributionBadge({
  originalPostId,
  originalAuthorName,
  depth = 1,
  className = '',
}: RemixAttributionBadgeProps) {
  const depthText = depth > 1 ? ` (${depth}${getOrdinalSuffix(depth)} generation)` : '';

  return (
    <Link
      href={`/studio/community/${originalPostId}`}
      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-300 text-sm font-medium hover:bg-purple-200 dark:hover:bg-purple-900/50 transition-colors ${className}`}
    >
      <Sparkles className="w-4 h-4" />
      <span>
        Remixed from <span className="font-semibold">{originalAuthorName}</span>
        {depthText}
      </span>
    </Link>
  );
}

function getOrdinalSuffix(num: number): string {
  const j = num % 10;
  const k = num % 100;

  if (j === 1 && k !== 11) {
    return 'st';
  }
  if (j === 2 && k !== 12) {
    return 'nd';
  }
  if (j === 3 && k !== 13) {
    return 'rd';
  }
  return 'th';
}

