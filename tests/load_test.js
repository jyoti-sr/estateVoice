// load-test.js
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.BASE_URL || 'https://estatevoice.onrender.com';

export const options = {
  scenarios: {
    browser_traffic: {
      executor: 'ramping-vus',
      startVUs: 1,
      stages: [
        { duration: '30s', target: 5 },
        { duration: '1m', target: 15 },
        { duration: '30s', target: 0 },
      ],
      gracefulRampDown: '15s',
    },
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: ['p(95)<1500', 'p(99)<3000'],
  },
};

export default function () {
  const responses = http.batch([
    ['GET', `${BASE_URL}/`],
    ['GET', `${BASE_URL}/accounts/login/`],
    ['GET', `${BASE_URL}/accounts/password-reset/`],
    ['GET', `${BASE_URL}/accounts/register/`],
  ]);

  for (const response of responses) {
    check(response, {
      'response is successful': (r) => r.status >= 200 && r.status < 400,
      'response is reasonably fast': (r) => r.timings.duration < 3000,
    });
  }

  sleep(Math.random() * 2 + 1);
}
