import http from 'k6/http';
import { check } from 'k6';
import { Trend, Rate, Counter } from 'k6/metrics';
import exec from 'k6/execution';

const BASE = 'https://api.logiandes.local:8443';

const SECRET = open(
    '../security/keycloak/secrets/integraciones.secret'
).trim();

const PROFILE = __ENV.PROFILE || 'smoke';

const RUN_ID = __ENV.RUN_ID || String(Date.now());

const PREFIX = `T7-${PROFILE.toUpperCase()}-${RUN_ID}`;

const latency = new Trend('pedidos_latency', true);
const errors = new Rate('pedidos_error_rate');
const accepted = new Counter('pedidos_accepted');
const rejected = new Counter('pedidos_rejected');
const authErrors = new Counter('auth_errors');
const rateLimited = new Counter('pedidos_http_429');

const profiles = {

    smoke: {
        executor: 'constant-arrival-rate',
        rate: 2,
        timeUnit: '1s',
        duration: '30s',
        preAllocatedVUs: 4,
        maxVUs: 8,
    },

    ramp: {
        executor: 'ramping-arrival-rate',
        startRate: 2,
        timeUnit: '1s',
        preAllocatedVUs: 10,
        maxVUs: 20,
        stages: [
            { duration: '1m', target: 2 },
            { duration: '4m', target: 6 },
            { duration: '4m', target: 6 },
            { duration: '1m', target: 0 },
        ],
    },

    spike: {
        executor: 'ramping-arrival-rate',
        startRate: 2,
        timeUnit: '1s',
        preAllocatedVUs: 15,
        maxVUs: 30,
        stages: [
            { duration: '2m', target: 2 },
            { duration: '1s', target: 12 },
            { duration: '58s', target: 12 },
            { duration: '1s', target: 2 },
            { duration: '2m', target: 2 },
        ],
    },

    sustained: {
        executor: 'constant-arrival-rate',
        rate: 6,
        timeUnit: '1s',
        duration: '20m',
        preAllocatedVUs: 10,
        maxVUs: 25,
    },

};

if (!profiles[PROFILE]) {
    throw new Error(`Perfil desconocido: ${PROFILE}`);
}

export const options = {

    scenarios: {
        pedidos: profiles[PROFILE],
    },

    insecureSkipTLSVerify: false,

    summaryTrendStats: [
        'avg', 'min', 'med', 'max',
        'p(90)', 'p(95)', 'p(99)', 'count'
    ],

    thresholds: {
        pedidos_latency: ['p(95)<400'],
        pedidos_error_rate: ['rate<0.001'],
        pedidos_accepted: ['count>0'],
        auth_errors: ['count==0'],
        pedidos_http_429: ['count==0'],
        dropped_iterations: ['count==0'],
        checks: ['rate>0.999'],
    },

};

let token = null;
let tokenExpiry = 0;

function authenticate() {

    const response = http.post(
        BASE + '/realms/logiandes/protocol/openid-connect/token',
        {
            grant_type: 'client_credentials',
            client_id: 'integraciones',
            client_secret: SECRET,
        },
        {
            timeout: '15s',
            tags: {
                name: 'oauth_token',
                endpoint: 'auth',
            },
        }
    );

    const ok = response.status === 200;

    authErrors.add(ok ? 0 : 1);

    if (!ok) {
        console.error(
            `ERROR AUTENTICACION: HTTP ${response.status}`
        );
        return false;
    }

    const data = response.json();

    token = data.access_token;

    tokenExpiry = Date.now() +
        Math.max(
            1,
            data.expires_in - 20 - Math.random() * 20
        ) * 1000;

    return Boolean(token);
}

export function setup() {

    console.log(`PERFIL: ${PROFILE}`);
    console.log(`PREFIJO: ${PREFIX}`);

    if (!authenticate()) {
        throw new Error('Autenticacion inicial fallida');
    }

    return {
        token: token,
        expiry: tokenExpiry,
    };
}

export default function (data) {

    if (!token) {
        token = data.token;
        tokenExpiry = data.expiry -
            Math.random() * 20000;
    }

    if (Date.now() >= tokenExpiry) {

        if (!authenticate()) {
            errors.add(true);
            rejected.add(1);
            return;
        }

    }

    const reference =
        `${PREFIX}-${exec.scenario.iterationInTest}`;

    const payload = JSON.stringify({
        referencia: reference,
        cliente: 'Prueba rendimiento Tarea 7',
        monto: '150.00',
        simular_fallo: null,
    });

    const response = http.post(
        BASE + '/api/pedidos',
        payload,
        {
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`,
            },
            timeout: '10s',
            tags: {
                name: 'POST /api/pedidos',
                endpoint: 'pedidos',
            },
        }
    );

    const ok = response.status === 201;

    latency.add(response.timings.duration);
    errors.add(!ok);

    accepted.add(ok ? 1 : 0);
    rejected.add(ok ? 0 : 1);

    rateLimited.add(
        response.status === 429 ? 1 : 0
    );

    check(response, {
        'Pedido aceptado HTTP 201': r => r.status === 201,
    });

    if (!ok) {
        console.error(
            `PEDIDO ERROR: HTTP ${response.status} REF=${reference}`
        );
    }
}

export function handleSummary(data) {

    delete data.setup_data;

    return {
        [`evidencias/tarea7/E717-${PROFILE}-${RUN_ID}-summary.json`]:
            JSON.stringify(data, null, 2),

        stdout:
            '\n=== RESUMEN LOGIANDES TAREA 7 ===\n' +
            JSON.stringify(data.metrics, null, 2) +
            '\n',
    };
}
