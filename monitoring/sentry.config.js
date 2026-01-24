/**
 * Sentry Configuration for Error Tracking and Performance Monitoring
 */

const { init, configureScope, captureException } = require('@sentry/node');
const { ProfilingIntegration } = require('@sentry/profiling-node');
const { nodeProfilingIntegration } = require('@sentry/profiling-node');

// Sentry initialization for Node.js/Backend
const initSentry = () => {
  init({
    dsn: process.env.SENTRY_DSN,
    environment: process.env.ENVIRONMENT || 'production',
    release: process.env.APP_VERSION || '1.0.0',

    // Performance Monitoring
    tracesSampleRate: process.env.SENTRY_TRACES_SAMPLE_RATE || 0.1,
    profilesSampleRate: 0.1, // Profiling for 10% of transactions

    // Integrations
    integrations: [
      // HTTP integration for automatic request/response tracking
      new Sentry.Integrations.Http({ tracing: true }),

      // Express integration for Express.js apps
      new Sentry.Integrations.Express({ app: true }),

      // Profiling integration for performance profiling
      nodeProfilingIntegration(),

      // PostgreSQL integration
      new Sentry.Integrations.Postgres(),

      // Redis integration
      new Sentry.Integrations.Redis(),
    ],

    // Before send hook for data sanitization
    beforeSend(event, hint) {
      // Filter out sensitive data
      if (event.request) {
        // Remove sensitive headers
        const sensitiveHeaders = ['authorization', 'cookie', 'x-api-key'];
        sensitiveHeaders.forEach(header => {
          if (event.request.headers && event.request.headers[header]) {
            event.request.headers[header] = '[REDACTED]';
          }
        });

        // Remove sensitive query params
        if (event.request.query_string) {
          const sanitized = event.request.query_string
            .replace(/api_key=[^&]+/gi, 'api_key=[REDACTED]')
            .replace(/token=[^&]+/gi, 'token=[REDACTED]')
            .replace(/password=[^&]+/gi, 'password=[REDACTED]');
          event.request.query_string = sanitized;
        }
      }

      // Filter out specific errors
      const error = hint.originalException;
      if (error && error.message) {
        // Don't send client cancellation errors
        if (error.message.includes('Client network socket disconnected')) {
          return null;
        }
        // Don't send rate limit errors (too noisy)
        if (error.statusCode === 429) {
          return null;
        }
      }

      return event;
    },

    // Ignore specific errors
    ignoreErrors: [
      // Browser errors
      'ResizeObserver loop limit exceeded',
      'Non-Error promise rejection captured',
      // Network errors
      'NetworkError',
      'Failed to fetch',
      // Client disconnections
      'Client network socket disconnected',
    ],

    // Breadcrumb configuration
    beforeBreadcrumb(breadcrumb, hint) {
      // Filter out noisy breadcrumbs
      if (breadcrumb.category === 'console' && breadcrumb.level === 'debug') {
        return null;
      }

      // Sanitize database queries
      if (breadcrumb.category === 'query') {
        if (breadcrumb.data && breadcrumb.data.query) {
          // Replace actual values with placeholders
          breadcrumb.data.query = breadcrumb.data.query
            .replace(/'[^']*'/g, '?')
            .replace(/\d+/g, '?');
        }
      }

      return breadcrumb;
    },

    // Attachment configuration
    attachStacktrace: true,

    // Session tracking
    autoSessionTracking: true,

    // Release health
    enableTracing: true,
  });

  // Set initial user context
  configureScope((scope) => {
    scope.setTag('component', 'backend');
    scope.setLevel('error');
    scope.setContext('runtime', {
      name: 'Node.js',
      version: process.version,
    });
  });
};

// Sentry configuration for Next.js/Frontend
const sentryWebpackPluginOptions = {
  org: process.env.SENTRY_ORG,
  project: process.env.SENTRY_PROJECT,
  authToken: process.env.SENTRY_AUTH_TOKEN,

  // Suppresses source map uploading logs during build
  silent: true,

  // Upload source maps
  include: '.next',
  ignore: ['node_modules'],

  // Automatically release
  release: process.env.APP_VERSION || '1.0.0',

  // Upload debug symbols
  debug: false,

  // URL prefix for source maps
  urlPrefix: '~/_next',

  // Clean up source maps after upload
  cleanArtifacts: true,

  // Associate commits
  setCommits: {
    auto: true,
  },

  // Deploy information
  deploy: {
    env: process.env.ENVIRONMENT || 'production',
  },
};

// Error boundary component for React
const ErrorBoundary = ({ children, fallback }) => {
  const [hasError, setHasError] = React.useState(false);

  React.useEffect(() => {
    const errorHandler = (error) => {
      setHasError(true);
      captureException(error);
    };

    window.addEventListener('error', errorHandler);
    window.addEventListener('unhandledrejection', errorHandler);

    return () => {
      window.removeEventListener('error', errorHandler);
      window.removeEventListener('unhandledrejection', errorHandler);
    };
  }, []);

  if (hasError) {
    return fallback || <div>Something went wrong. Please try again.</div>;
  }

  return children;
};

// Custom error class for better error tracking
class ApplicationError extends Error {
  constructor(message, code, statusCode, context = {}) {
    super(message);
    this.name = 'ApplicationError';
    this.code = code;
    this.statusCode = statusCode;
    this.context = context;
    this.timestamp = new Date().toISOString();

    // Capture error in Sentry with context
    captureException(this, {
      tags: {
        error_code: code,
        status_code: statusCode,
      },
      contexts: {
        application: context,
      },
    });
  }
}

// Utility function for capturing metrics
const captureMetric = (name, value, unit = 'none', tags = {}) => {
  if (typeof window !== 'undefined' && window.Sentry) {
    window.Sentry.metrics.gauge(name, value, {
      unit,
      tags,
    });
  }
};

module.exports = {
  initSentry,
  sentryWebpackPluginOptions,
  ErrorBoundary,
  ApplicationError,
  captureMetric,
};