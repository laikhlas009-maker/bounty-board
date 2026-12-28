import axios from 'axios';
import MockAdapter from 'axios-mock-adapter';
import { TongxinLockService } from '../src/tongxin-lock';
import { Logger } from '../src/logger';

describe('TongxinLockService', () => {
  const mock = new MockAdapter(axios);
  const config = {
    baseUrl: 'https://api.tongxin.com',
    apiKey: 'test-key',
    maxRetries: 2,
    retryDelayMs: 10,
  };
  const logger = new Logger();
  const service = new TongxinLockService(config, logger);

  afterEach(() => {
    mock.reset();
  });

  test('checkout succeeds on first try', async () => {
    mock.onPost('/checkout').reply(200, { token: 'abc123' });
    const token = await service.checkout('room1', 'guest1');
    expect(token).toBe('abc123');
  });

  test('checkout retries on transient error and eventually succeeds', async () => {
    mock
      .onPost('/checkout')
      .replyOnce(500)
      .onPost('/checkout')
      .replyOnce(502)
      .onPost('/checkout')
      .reply(200, { token: 'retry123' });
    const token = await service.checkout('room2', 'guest2');
    expect(token).toBe('retry123');
  });

  test('checkout fails after max retries', async () => {
    mock.onPost('/checkout').reply(503);
    await expect(service.checkout('room3', 'guest3')).rejects.toThrow();
  });

  test('returnCard succeeds', async () => {
    mock.onPost('/return/abc123').reply(200);
    await expect(service.returnCard('abc123')).resolves.toBeUndefined();
  });
});
