import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { Logger } from './logger';

/**
 * Configuration for the Tongxin lock integration.
 */
export interface TongxinConfig {
  /** Base URL of the Tongxin API */
  baseUrl: string;
  /** API key or token used for authentication */
  apiKey: string;
  /** Maximum number of retry attempts for transient failures */
  maxRetries?: number;
  /** Base delay in ms between retries (exponential back‑off will be applied) */
  retryDelayMs?: number;
}

/**
 * Service responsible for communicating with the Tongxin lock system.
 * It exposes two high‑level operations:
 *  - checkout: lock a room for a guest.
 *  - returnCard: unlock the room and return the card.
 */
export class TongxinLockService {
  private readonly http: AxiosInstance;
  private readonly logger: Logger;
  private readonly maxRetries: number;
  private readonly retryDelayMs: number;

  constructor(private readonly config: TongxinConfig, logger?: Logger) {
    this.logger = logger ?? new Logger();
    this.maxRetries = config.maxRetries ?? 3;
    this.retryDelayMs = config.retryDelayMs ?? 500;
    this.http = axios.create({
      baseURL: config.baseUrl,
      headers: {
        Authorization: `Bearer ${config.apiKey}`,
        'Content-Type': 'application/json',
      },
      timeout: 10_000,
    });
  }

  /**
   * Checkout a room for a guest.
   * @param roomId Identifier of the room.
   * @param guestId Identifier of the guest.
   * @returns Promise resolving to the lock token.
   */
  async checkout(roomId: string, guestId: string): Promise<string> {
    const payload = { roomId, guestId };
    const endpoint = '/checkout';
    this.logger.info(`Initiating checkout for room ${roomId} guest ${guestId}`);
    const response = await this.requestWithRetry<CheckoutResponse>(
      'POST',
      endpoint,
      payload,
    );
    this.logger.info(`Checkout successful: token=${response.token}`);
    return response.token;
  }

  /**
   * Return a card (unlock the room).
   * @param token The lock token obtained from checkout.
   * @returns Promise resolving when the operation completes.
   */
  async returnCard(token: string): Promise<void> {
    const endpoint = `/return/${encodeURIComponent(token)}`;
    this.logger.info(`Initiating card return for token ${token}`);
    await this.requestWithRetry<void>('POST', endpoint, null);
    this.logger.info(`Card return successful for token ${token}`);
  }

  /**
   * Generic request wrapper with retry logic.
   */
  private async requestWithRetry<T>(
    method: 'GET' | 'POST' | 'PUT' | 'DELETE',
    url: string,
    data: any,
  ): Promise<T> {
    let attempt = 0;
    while (true) {
      try {
        const resp: AxiosResponse<T> = await this.http.request<T>({
          method,
          url,
          data,
        });
        return resp.data;
      } catch (err: any) {
        attempt++;
        const isTransient = this.isTransientError(err);
        if (!isTransient || attempt > this.maxRetries) {
          this.logger.error(`Request failed after ${attempt} attempts: ${err.message}`);
          throw err;
        }
        const delay = this.retryDelayMs * 2 ** (attempt - 1);
        this.logger.warn(`Transient error (${err.message}). Retrying in ${delay}ms (attempt ${attempt})`);
        await this.sleep(delay);
      }
    }
  }

  private isTransientError(err: any): boolean {
    if (!err.response) return true; // network or timeout
    const status = err.response.status;
    return status >= 500 && status < 600; // server errors
  }

  private sleep(ms: number): Promise<void> {
    return new Promise((resolve) => setTimeout(resolve, ms));
  }
}

interface CheckoutResponse {
  token: string;
}

export default TongxinLockService;
