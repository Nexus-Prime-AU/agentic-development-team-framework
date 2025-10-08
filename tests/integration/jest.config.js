/**
 * Jest Configuration for SDLC Framework Integration Tests
 */

module.exports = {
  testEnvironment: 'node',
  testMatch: ['**/test_*.js'],
  testTimeout: 60000,
  verbose: true,
  bail: false,
  collectCoverage: false,
  maxWorkers: 1, // Run tests serially to avoid port conflicts
  setupFilesAfterEnv: [],
  globalSetup: undefined,
  globalTeardown: undefined,
};
