import axios, { AxiosInstance } from 'axios';

interface ApiResponse<T> {
  status: string;
  data?: T;
  message?: string;
  total?: number;
  page?: number;
  per_page?: number;
  pages?: number;
}

interface Video {
  id: number;
  bv_id: string;
  av_id?: number;
  title: string;
  description: string;
  view_count: number;
  like_count: number;
  comment_count: number;
  coin_count?: number;
  favorite_count?: number;
  share_count?: number;
  author_id: number;
  author_name: string;
  duration: number;
  category?: string;
  tags?: string;
  upload_date: string;
  crawl_time: string;
  url: string;
}

interface Author {
  id: number;
  user_id: number;
  nickname: string;
  avatar_url?: string;
  followers: number;
  following: number;
  video_count: number;
  description: string;
  verified: boolean;
  verification_type?: string;
  region?: string;
  gender?: string;
  created_date: string;
  crawl_time: string;
  url: string;
}

class ApiClient {
  private client: AxiosInstance;
  private baseURL: string = 'http://localhost:5000/api';

  constructor() {
    this.client = axios.create({
      baseURL: this.baseURL,
      timeout: 10000,
      headers: {
        'Content-Type': 'application/json'
      }
    });

    // 响应拦截器
    this.client.interceptors.response.use(
      response => response.data,
      error => {
        console.error('API错误:', error);
        return Promise.reject(error);
      }
    );
  }

  /**
   * 健康检查
   */
  async healthCheck(): Promise<ApiResponse<any>> {
    return this.client.get('/health');
  }

  /**
   * 获取视频列表
   */
  async getVideos(page: number = 1, perPage: number = 10, search: string = ''): Promise<ApiResponse<Video[]>> {
    return this.client.get('/videos', {
      params: { page, per_page: perPage, search }
    });
  }

  /**
   * 获取视频详情
   */
  async getVideoDetail(videoId: number): Promise<ApiResponse<Video>> {
    return this.client.get(`/videos/${videoId}`);
  }

  /**
   * 获取作者列表
   */
  async getAuthors(page: number = 1, perPage: number = 10, search: string = ''): Promise<ApiResponse<Author[]>> {
    return this.client.get('/authors', {
      params: { page, per_page: perPage, search }
    });
  }

  /**
   * 获取作者详情
   */
  async getAuthorDetail(authorId: number): Promise<ApiResponse<Author & { videos: Video[] }>> {
    return this.client.get(`/authors/${authorId}`);
  }

  /**
   * 获取统计信息
   */
  async getStatistics(): Promise<ApiResponse<any>> {
    return this.client.get('/statistics');
  }
}

export const apiClient = new ApiClient();
export type { Video, Author, ApiResponse };
