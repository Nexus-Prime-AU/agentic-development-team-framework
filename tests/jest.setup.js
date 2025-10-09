/**
 * Jest Setup Configuration
 *
 * Global setup for all Jest tests
 * Configures Puppeteer and test environment
 */

// Extend Jest timeout for slow tests
jest.setTimeout(30000);

// Global test configuration
global.BASE_URL = process.env.BASE_URL || 'http://localhost:5000';
global.HEADLESS = process.env.HEADLESS !== 'false';

// Console formatting
const originalLog = console.log;
console.log = (...args) => {
  const timestamp = new Date().toISOString();
  originalLog(`[${timestamp}]`, ...args);
};

// Before all tests
beforeAll(async () => {
  console.log('🚀 Starting integration test suite...');
  console.log(`📍 Base URL: ${global.BASE_URL}`);
  console.log(`🖥️  Headless: ${global.HEADLESS}`);
});

// After all tests
afterAll(async () => {
  console.log('✅ Integration test suite completed');
});
