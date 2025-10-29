'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { studioAPI } from '@/lib/api';
import { Sparkles, TrendingUp, Coins, Loader2, Image as ImageIcon } from 'lucide-react';
import { toast } from 'react-hot-toast';

interface MostRemixedPost {
  post_id: number;
  title: string;
  image_url: string | null;
  reuse_count: number;
  created_at: string;
}

interface RecentActivity {
  remix_event_id: number;
  source_post_id: number;
  source_post_title: string;
  remixer_user_id: number;
  remixer_name: string;
  created_at: string;
  reward_credits: number;
}

interface RemixAnalytics {
  user_id: number;
  user_name: string;
  total_remixes: number;
  credits_earned: number;
  remix_rate: number;
  most_remixed_posts: MostRemixedPost[];
  recent_activity: RecentActivity[];
}

interface RemixAnalyticsDashboardProps {
  userId: number;
  className?: string;
}

export default function RemixAnalyticsDashboard({
  userId,
  className = '',
}: RemixAnalyticsDashboardProps) {
  const [analytics, setAnalytics] = useState<RemixAnalytics | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAnalytics();
  }, [userId]);

  const loadAnalytics = async () => {
    try {
      setLoading(true);
      const response = await studioAPI.getUserRemixAnalytics(userId);
      setAnalytics(response.data);
    } catch (error) {
      console.error('Failed to load remix analytics:', error);
      toast.error('Failed to load remix analytics');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className={`flex items-center justify-center py-12 ${className}`}>
        <Loader2 className="w-8 h-8 animate-spin text-purple-600" />
      </div>
    );
  }

  if (!analytics) {
    return null;
  }

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Stats Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {/* Total Remixes */}
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-purple-100 dark:bg-purple-900/30 rounded-lg">
              <Sparkles className="w-6 h-6 text-purple-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400">Total Remixes</p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                {analytics.total_remixes}
              </p>
            </div>
          </div>
        </div>

        {/* Credits Earned */}
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-green-100 dark:bg-green-900/30 rounded-lg">
              <Coins className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400">Credits Earned</p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                {analytics.credits_earned}
              </p>
            </div>
          </div>
        </div>

        {/* Remix Rate */}
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <div className="flex items-center gap-3">
            <div className="p-3 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
              <TrendingUp className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400">Remix Rate</p>
              <p className="text-2xl font-bold text-gray-900 dark:text-white">
                {analytics.remix_rate}
              </p>
              <p className="text-xs text-gray-500 dark:text-gray-400">per post</p>
            </div>
          </div>
        </div>
      </div>

      {/* Most Remixed Posts */}
      {analytics.most_remixed_posts.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
            <ImageIcon className="w-5 h-5 text-purple-600" />
            Most Remixed Posts
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {analytics.most_remixed_posts.map((post) => (
              <Link
                key={post.post_id}
                href={`/studio/community/${post.post_id}`}
                className="group"
              >
                <div className="relative aspect-square rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-700">
                  {post.image_url ? (
                    <Image
                      src={post.image_url}
                      alt={post.title}
                      fill
                      className="object-cover group-hover:scale-110 transition-transform duration-200"
                    />
                  ) : (
                    <div className="w-full h-full flex items-center justify-center">
                      <ImageIcon className="w-12 h-12 text-gray-400" />
                    </div>
                  )}
                  <div className="absolute top-2 right-2 bg-purple-600 text-white px-2 py-1 rounded-full text-xs font-semibold flex items-center gap-1">
                    <Sparkles className="w-3 h-3" />
                    {post.reuse_count}
                  </div>
                </div>
                <p className="mt-2 text-sm font-medium text-gray-900 dark:text-white truncate">
                  {post.title}
                </p>
              </Link>
            ))}
          </div>
        </div>
      )}

      {/* Recent Activity */}
      {analytics.recent_activity.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-purple-600" />
            Recent Remix Activity
          </h3>
          <div className="space-y-3">
            {analytics.recent_activity.map((activity) => (
              <div
                key={activity.remix_event_id}
                className="flex items-center justify-between py-3 border-b border-gray-200 dark:border-gray-700 last:border-0"
              >
                <div className="flex-1">
                  <p className="text-sm text-gray-900 dark:text-white">
                    <Link
                      href={`/studio/users/${activity.remixer_user_id}`}
                      className="font-semibold text-purple-600 hover:text-purple-700 dark:hover:text-purple-500"
                    >
                      {activity.remixer_name}
                    </Link>
                    {' '}remixed{' '}
                    <Link
                      href={`/studio/community/${activity.source_post_id}`}
                      className="font-medium text-gray-900 dark:text-white hover:text-purple-600 dark:hover:text-purple-500"
                    >
                      {activity.source_post_title}
                    </Link>
                  </p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                    {new Date(activity.created_at).toLocaleDateString('en-US', {
                      month: 'short',
                      day: 'numeric',
                      year: 'numeric',
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </p>
                </div>
                <div className="flex items-center gap-1 text-green-600 dark:text-green-500 font-semibold text-sm">
                  <Coins className="w-4 h-4" />
                  +{activity.reward_credits}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Empty State */}
      {analytics.total_remixes === 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700 p-12 text-center">
          <Sparkles className="w-16 h-16 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            No Remixes Yet
          </h3>
          <p className="text-gray-600 dark:text-gray-400">
            Your content hasn't been remixed yet. Keep creating amazing content!
          </p>
        </div>
      )}
    </div>
  );
}

