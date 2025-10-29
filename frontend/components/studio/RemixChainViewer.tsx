'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { studioAPI } from '@/lib/api';
import { Sparkles, ChevronRight, Loader2 } from 'lucide-react';
import { toast } from 'react-hot-toast';

interface ChainItem {
  post_id: number;
  title: string;
  image_url: string | null;
  user_id: number;
  user_name: string;
  created_at: string;
  depth: number;
  is_current?: boolean;
}

interface RemixChainViewerProps {
  postId: number;
  className?: string;
}

export default function RemixChainViewer({ postId, className = '' }: RemixChainViewerProps) {
  const [chain, setChain] = useState<ChainItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [isRemix, setIsRemix] = useState(false);

  useEffect(() => {
    loadRemixChain();
  }, [postId]);

  const loadRemixChain = async () => {
    try {
      setLoading(true);
      const response = await studioAPI.getRemixChain(postId);
      setChain(response.data.chain || []);
      setIsRemix(response.data.is_remix || false);
    } catch (error) {
      console.error('Failed to load remix chain:', error);
      toast.error('Failed to load remix chain');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className={`flex items-center justify-center py-8 ${className}`}>
        <Loader2 className="w-6 h-6 animate-spin text-purple-600" />
      </div>
    );
  }

  if (!isRemix || chain.length <= 1) {
    return null;
  }

  return (
    <div className={`bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6 ${className}`}>
      <div className="flex items-center gap-2 mb-4">
        <Sparkles className="w-5 h-5 text-purple-600" />
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
          Remix Chain
        </h3>
        <span className="text-sm text-gray-500 dark:text-gray-400">
          ({chain.length} {chain.length === 1 ? 'generation' : 'generations'})
        </span>
      </div>

      <div className="flex items-center gap-3 overflow-x-auto pb-2">
        {chain.map((item, index) => (
          <React.Fragment key={item.post_id}>
            {/* Chain Item */}
            <Link
              href={`/studio/community/${item.post_id}`}
              className={`flex-shrink-0 group ${
                item.is_current
                  ? 'ring-2 ring-purple-500 ring-offset-2 dark:ring-offset-gray-800'
                  : ''
              }`}
            >
              <div className="relative w-24 h-24 rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-700">
                {item.image_url ? (
                  <Image
                    src={item.image_url}
                    alt={item.title}
                    fill
                    className="object-cover group-hover:scale-110 transition-transform duration-200"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <Sparkles className="w-8 h-8 text-gray-400" />
                  </div>
                )}
              </div>
              <div className="mt-2 max-w-[96px]">
                <p className="text-xs font-medium text-gray-900 dark:text-white truncate">
                  {item.user_name}
                </p>
                <p className="text-xs text-gray-500 dark:text-gray-400 truncate">
                  {item.is_current ? 'Current' : `Gen ${item.depth + 1}`}
                </p>
              </div>
            </Link>

            {/* Arrow */}
            {index < chain.length - 1 && (
              <ChevronRight className="flex-shrink-0 w-5 h-5 text-gray-400" />
            )}
          </React.Fragment>
        ))}
      </div>

      <div className="mt-4 pt-4 border-t border-gray-200 dark:border-gray-700">
        <p className="text-sm text-gray-600 dark:text-gray-400">
          This is a <span className="font-semibold text-purple-600">{getOrdinalText(chain.length)}</span> generation remix.
          {chain.length > 1 && (
            <>
              {' '}Original by{' '}
              <Link
                href={`/studio/users/${chain[0].user_id}`}
                className="font-semibold text-purple-600 hover:text-purple-700 dark:hover:text-purple-500"
              >
                {chain[0].user_name}
              </Link>
              .
            </>
          )}
        </p>
      </div>
    </div>
  );
}

function getOrdinalText(num: number): string {
  const ordinals = ['', '1st', '2nd', '3rd', '4th', '5th', '6th', '7th', '8th', '9th', '10th'];
  return ordinals[num] || `${num}th`;
}

