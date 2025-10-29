'use client';

import { useState, useEffect } from 'react';
import { followsAPI } from '@/lib/api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Users, UserPlus, Loader2, Instagram, Twitter, Linkedin } from 'lucide-react';
import FollowButton from './FollowButton';
import toast from 'react-hot-toast';
import Link from 'next/link';

interface UserProfile {
  id: number;
  full_name: string;
  username: string | null;
  email: string;
  bio: string | null;
  instagram_url: string | null;
  twitter_url: string | null;
  linkedin_url: string | null;
  created_at: string;
  follower_count: number;
  following_count: number;
  post_count: number;
  is_following: boolean | null;
  follows_you: boolean | null;
}

interface FollowerItem {
  user: UserProfile;
  followed_at: string;
}

interface FollowingItem {
  user: UserProfile;
  followed_at: string;
}

interface FollowListProps {
  userId: number;
  currentUserId?: number;
  defaultTab?: 'followers' | 'following';
}

export default function FollowList({ userId, currentUserId, defaultTab = 'followers' }: FollowListProps) {
  const [activeTab, setActiveTab] = useState(defaultTab);
  const [followers, setFollowers] = useState<FollowerItem[]>([]);
  const [following, setFollowing] = useState<FollowingItem[]>([]);
  const [followersTotal, setFollowersTotal] = useState(0);
  const [followingTotal, setFollowingTotal] = useState(0);
  const [followersPage, setFollowersPage] = useState(1);
  const [followingPage, setFollowingPage] = useState(1);
  const [followersHasMore, setFollowersHasMore] = useState(false);
  const [followingHasMore, setFollowingHasMore] = useState(false);
  const [isLoadingFollowers, setIsLoadingFollowers] = useState(false);
  const [isLoadingFollowing, setIsLoadingFollowing] = useState(false);

  // Load followers
  useEffect(() => {
    if (activeTab === 'followers') {
      loadFollowers();
    }
  }, [activeTab, followersPage]);

  // Load following
  useEffect(() => {
    if (activeTab === 'following') {
      loadFollowing();
    }
  }, [activeTab, followingPage]);

  const loadFollowers = async () => {
    setIsLoadingFollowers(true);
    try {
      const response = await followsAPI.getFollowers(userId, followersPage, 20);
      const data = response.data;
      
      if (followersPage === 1) {
        setFollowers(data.followers);
      } else {
        setFollowers(prev => [...prev, ...data.followers]);
      }
      
      setFollowersTotal(data.total);
      setFollowersHasMore(data.has_more);
    } catch (error: any) {
      console.error('Error loading followers:', error);
      toast.error(error.normalizedMessage || 'Failed to load followers');
    } finally {
      setIsLoadingFollowers(false);
    }
  };

  const loadFollowing = async () => {
    setIsLoadingFollowing(true);
    try {
      const response = await followsAPI.getFollowing(userId, followingPage, 20);
      const data = response.data;
      
      if (followingPage === 1) {
        setFollowing(data.following);
      } else {
        setFollowing(prev => [...prev, ...data.following]);
      }
      
      setFollowingTotal(data.total);
      setFollowingHasMore(data.has_more);
    } catch (error: any) {
      console.error('Error loading following:', error);
      toast.error(error.normalizedMessage || 'Failed to load following');
    } finally {
      setIsLoadingFollowing(false);
    }
  };

  const handleFollowChange = (userId: number, isFollowing: boolean) => {
    // Update the follow status in the lists
    setFollowers(prev => prev.map(item => 
      item.user.id === userId 
        ? { ...item, user: { ...item.user, is_following: isFollowing } }
        : item
    ));
    setFollowing(prev => prev.map(item => 
      item.user.id === userId 
        ? { ...item, user: { ...item.user, is_following: isFollowing } }
        : item
    ));
  };

  const UserCard = ({ user, followedAt }: { user: UserProfile; followedAt: string }) => {
    const initials = user.full_name
      .split(' ')
      .map(n => n[0])
      .join('')
      .toUpperCase()
      .slice(0, 2);

    const isCurrentUser = currentUserId === user.id;

    return (
      <Card className="hover:shadow-md transition-shadow">
        <CardContent className="p-4">
          <div className="flex items-start justify-between gap-4">
            <div className="flex items-start gap-3 flex-1">
              <Avatar className="w-12 h-12">
                <AvatarFallback className="bg-gradient-to-br from-blue-500 to-purple-600 text-white">
                  {initials}
                </AvatarFallback>
              </Avatar>
              
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <h3 className="font-semibold text-sm truncate">{user.full_name}</h3>
                  {user.follows_you && (
                    <span className="text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded-full">
                      Follows you
                    </span>
                  )}
                </div>
                
                {user.username && (
                  <p className="text-xs text-gray-500">@{user.username}</p>
                )}
                
                {user.bio && (
                  <p className="text-xs text-gray-600 mt-1 line-clamp-2">{user.bio}</p>
                )}
                
                <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
                  <span>{user.follower_count} followers</span>
                  <span>{user.post_count} posts</span>
                </div>
                
                {/* Social Links */}
                {(user.instagram_url || user.twitter_url || user.linkedin_url) && (
                  <div className="flex items-center gap-2 mt-2">
                    {user.instagram_url && (
                      <a
                        href={user.instagram_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-gray-400 hover:text-pink-600 transition-colors"
                      >
                        <Instagram className="w-4 h-4" />
                      </a>
                    )}
                    {user.twitter_url && (
                      <a
                        href={user.twitter_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-gray-400 hover:text-blue-500 transition-colors"
                      >
                        <Twitter className="w-4 h-4" />
                      </a>
                    )}
                    {user.linkedin_url && (
                      <a
                        href={user.linkedin_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-gray-400 hover:text-blue-700 transition-colors"
                      >
                        <Linkedin className="w-4 h-4" />
                      </a>
                    )}
                  </div>
                )}
              </div>
            </div>
            
            {!isCurrentUser && (
              <FollowButton
                userId={user.id}
                initialIsFollowing={user.is_following || false}
                onFollowChange={(isFollowing) => handleFollowChange(user.id, isFollowing)}
                size="sm"
                showIcon={false}
              />
            )}
          </div>
        </CardContent>
      </Card>
    );
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Users className="w-5 h-5" />
          Connections
        </CardTitle>
      </CardHeader>
      <CardContent>
        <Tabs value={activeTab} onValueChange={(value) => setActiveTab(value as 'followers' | 'following')}>
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="followers">
              Followers ({followersTotal})
            </TabsTrigger>
            <TabsTrigger value="following">
              Following ({followingTotal})
            </TabsTrigger>
          </TabsList>
          
          <TabsContent value="followers" className="space-y-3 mt-4">
            {isLoadingFollowers && followersPage === 1 ? (
              <div className="flex justify-center py-8">
                <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
              </div>
            ) : followers.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <Users className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                <p>No followers yet</p>
              </div>
            ) : (
              <>
                {followers.map((item) => (
                  <UserCard key={item.user.id} user={item.user} followedAt={item.followed_at} />
                ))}
                
                {followersHasMore && (
                  <Button
                    variant="outline"
                    className="w-full"
                    onClick={() => setFollowersPage(prev => prev + 1)}
                    disabled={isLoadingFollowers}
                  >
                    {isLoadingFollowers ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      'Load More'
                    )}
                  </Button>
                )}
              </>
            )}
          </TabsContent>
          
          <TabsContent value="following" className="space-y-3 mt-4">
            {isLoadingFollowing && followingPage === 1 ? (
              <div className="flex justify-center py-8">
                <Loader2 className="w-6 h-6 animate-spin text-gray-400" />
              </div>
            ) : following.length === 0 ? (
              <div className="text-center py-8 text-gray-500">
                <UserPlus className="w-12 h-12 mx-auto mb-2 text-gray-300" />
                <p>Not following anyone yet</p>
              </div>
            ) : (
              <>
                {following.map((item) => (
                  <UserCard key={item.user.id} user={item.user} followedAt={item.followed_at} />
                ))}
                
                {followingHasMore && (
                  <Button
                    variant="outline"
                    className="w-full"
                    onClick={() => setFollowingPage(prev => prev + 1)}
                    disabled={isLoadingFollowing}
                  >
                    {isLoadingFollowing ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      'Load More'
                    )}
                  </Button>
                )}
              </>
            )}
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  );
}

