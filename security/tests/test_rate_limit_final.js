import http from 'k6/http';
import { check } from 'k6';
import { Counter, Trend } from 'k6/metrics';

const accepted = new Counter('http_200');
const rejected = new Counter('http_429');
const unexpected = new Counter('http_unexpected');
const acceptedLatency = new Trend('accepted_latency', true);

http.setResponseCallback(http.expectedStatuses(200, 429));

export const options = {
    scenarios: {
        rate_limit_test: {
            executor: 'constant-arrival-rate',
            rate: 200,
            timeUnit: '1s',
            duration: '30s',
            preAllocatedVUs: 120,
            maxVUs: 200,
            gracefulStop: '10s',
        },
    },
    thresholds: {
        http_200: ['count>0'],
        http_429: ['count>0'],
        http_unexpected: ['count==0'],
        dropped_iterations: ['count==0'],
        checks: ['rate==1'],
    },
};

export default function () {

    const response = http.get(
        'https://localhost:8443/api/health',
        { timeout: '5s' }
    );

    accepted.add(response.status === 200 ? 1 : 0);
    rejected.add(response.status === 429 ? 1 : 0);
    unexpected.add(
        response.status !== 200 &&
        response.status !== 429 ? 1 : 0
    );

    if (response.status === 200) {
        acceptedLatency.add(response.timings.duration);
    }

    check(response, {
        'HTTP 200 o 429': (r) =>
            r.status === 200 || r.status === 429,
    });
}
