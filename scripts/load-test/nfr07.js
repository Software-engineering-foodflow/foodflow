import http from 'k6/http';
import { group, sleep } from 'k6';
import { Counter, Rate, Trend } from 'k6/metrics';
import exec from 'k6/execution';

// This name resolves inside the isolated Compose project's Docker network.
const api = __ENV.LOAD_API || 'http://foodflow-load-api:8000/api/v1';
const mode = __ENV.LOAD_MODE || 'overview';
const vus = Number(__ENV.LOAD_VUS || 10);
const ramp = __ENV.LOAD_RAMP === '1';
const profile = __ENV.LOAD_PROFILE === '1';
const duration = ramp ? '4m' : (__ENV.LOAD_DURATION || '3m');
const thinkTime = Number(__ENV.LOAD_THINK_SECONDS || 1);
const output = __ENV.LOAD_SUMMARY || 'summary.json';
const acceptance = __ENV.LOAD_ACCEPTANCE === '1';
const staffUsername = 'load-staff';
const targetUsername = 'load-observe';
const ok = http.expectedStatuses(200);
const jsonHeaders = { 'Content-Type': 'application/json' };

function requestMetrics(prefix) {
  return {
    requests: new Counter(prefix + '_requests'),
    failures: new Rate(prefix + '_failed'),
    serverErrors: new Counter(prefix + '_5xx'),
    duration: new Trend(prefix + '_duration', true),
  };
}

const totalMetrics = requestMetrics('load');
const queryMetrics = requestMetrics('query');
const successfulIssues = new Counter('issue_successes');
const successfulWastes = new Counter('waste_successes');
const endpointMetrics = {
  overview_all: requestMetrics('overview_all'),
  overview_location: requestMetrics('overview_location'),
  overview_status: requestMetrics('overview_status'),
  overview_search: requestMetrics('overview_search'),
  batches: requestMetrics('batches'),
  transactions: requestMetrics('transactions'),
  alerts_all: requestMetrics('alerts_all'),
  alerts_status: requestMetrics('alerts_status'),
  alerts_location: requestMetrics('alerts_location'),
  alerts_combined: requestMetrics('alerts_combined'),
  issue: requestMetrics('issue'),
  waste: requestMetrics('waste'),
  employee_update: requestMetrics('employee_update'),
};

function constantVus(count, fn) {
  return { executor: 'constant-vus', vus: count, duration, exec: fn, gracefulStop: '30s' };
}

function scenariosForMode() {
  if (profile) {
    if (mode !== 'mixed' || ramp || acceptance || !Number.isInteger(vus) || vus < 5 || vus % 5) {
      throw new Error('Profile requires mixed mode, non-acceptance, no ramp and multiples of 5 VUs');
    }
    if (!['3m', '5m'].includes(duration)) throw new Error('Profile requires 3m or 5m');
    const scenario = (exec, target) => ({
      executor: 'ramping-vus', exec, startVUs: 0, gracefulStop: '30s',
      stages: [{ duration: '30s', target }, { duration: duration === '5m' ? '270s' : '150s', target }],
    });
    return { query: scenario('query', vus * 4 / 5), writer: scenario('write', vus / 5) };
  }
  if (ramp) {
    if (mode !== 'mixed' || acceptance) throw new Error('Ramp requires non-acceptance mixed mode');
    const scenario = (exec, step) => ({
      executor: 'ramping-vus', exec, startVUs: 0, gracefulStop: '30s',
      stages: Array.from({ length: 8 }, (_, i) => (i + 1) * step).flatMap(target => [
        { duration: '10s', target }, { duration: '20s', target },
      ]),
    });
    return { query: scenario('query', 40), writer: scenario('write', 10) };
  }
  switch (mode) {
    case 'overview':
    case 'history':
    case 'alerts':
      return { query: constantVus(vus, 'query') };
    case 'mixed':
    case 'smoke':
      if (!Number.isInteger(vus) || vus < 2) throw new Error('mixed and smoke need at least 2 VUs');
      const writers = Math.max(1, Math.floor(vus / 5));
      return { query: constantVus(vus - writers, 'query'), writer: constantVus(writers, 'write') };
    case 'issue-baseline':
      return { writer: constantVus(1, 'write') };
    case 'account-overlap':
      return { writer: constantVus(1, 'write'), manager: constantVus(1, 'updateEmployee') };
    default:
      throw new Error('Unsupported LOAD_MODE ' + mode);
  }
}

if (!Number.isFinite(thinkTime) || thinkTime <= 0) {
  throw new Error('LOAD_THINK_SECONDS must be positive');
}
if (acceptance && (vus !== 10 || duration !== '3m' ||
    !['overview', 'history', 'alerts', 'mixed'].includes(mode))) {
  throw new Error('Acceptance requires 10 VUs, 3m, and an acceptance scenario');
}

const thresholds = acceptance ? {
  query_requests: ['count>0'],
  query_duration: ['p(95)<=3000'],
  load_failed: ['rate<0.01'],
} : {};
if (acceptance && mode === 'mixed') {
  thresholds.issue_successes = ['count>0'];
  thresholds.issue_5xx = ['count==0'];
  // D-1 修正後報廢即時扣庫存，混合負載的寫入改為領用與報廢交替。
  thresholds.waste_successes = ['count>0'];
  thresholds.waste_5xx = ['count==0'];
}
if (mode === 'smoke') {
  thresholds.load_failed = ['rate==0'];
  thresholds.query_requests = ['count>0'];
  thresholds.issue_successes = ['count>0'];
}

export const options = {
  scenarios: scenariosForMode(),
  thresholds,
  discardResponseBodies: true,
  summaryTrendStats: ['avg', 'min', 'med', 'max', 'p(90)', 'p(95)'],
  systemTags: ['status', 'method', 'name', 'group', 'scenario', 'expected_response', 'error_code'],
};

function setupRequest(method, path, body, cookies, expectedStatus = 200) {
  const response = http.request(method, api + path, body === null ? null : JSON.stringify(body), {
    headers: jsonHeaders,
    // The setup flow signs in both roles. Only send the explicit cookie for this request.
    jar: new http.CookieJar(),
    cookies,
    redirects: 0,
    responseType: 'text',
  });
  if (response.status !== expectedStatus) {
    throw new Error(method + ' ' + path + ' setup HTTP ' + response.status);
  }
  return { response, data: response.json() };
}

function login(username, password, role) {
  const { response, data } = setupRequest('POST', '/auth/login', { username, password });
  if (data.role !== role) throw new Error(username + ' does not have the expected role');
  const cookie = response.cookies.foodflow_session?.[0];
  if (!cookie) throw new Error('Expected foodflow_session cookie');
  return { foodflow_session: cookie.value };
}

function ensureStaff(adminCookies, username, password) {
  const { data } = setupRequest('GET', '/employees?search=' + username, null, adminCookies);
  const existing = data.items.find((employee) => employee.username === username);
  if (existing) {
    if (existing.role !== 'STAFF' || !existing.is_active) {
      throw new Error(username + ' must be an active test staff account');
    }
    return existing;
  }
  return setupRequest('POST', '/employees', {
    username, name: username, password, role: 'STAFF',
  }, adminCookies, 201).data;
}

function verifyHistoryRoutes(ingredient, cookies) {
  const batches = setupRequest('GET', '/inventory/' + ingredient.id + '/batches', null, cookies).data;
  if (batches.ingredient_id !== ingredient.id || batches.page !== 1 || batches.total !== 10 ||
      !Array.isArray(batches.items) || batches.items.length !== 10 ||
      !batches.items.every((batch) => typeof batch.id === 'string' &&
        batch.ingredient_id === ingredient.id && typeof batch.expiry_status === 'string')) {
    throw new Error('Unexpected ingredient batch list response');
  }
  const path = '/inventory/batches/' + batches.items[0].id + '/transactions';
  const history = setupRequest('GET', path, null, cookies).data;
  if (history.page !== 1 || !Number.isInteger(history.total) || history.total < 4 ||
      !Array.isArray(history.items) ||
      history.items.length < 4 || !history.items.every((transaction) =>
        typeof transaction.id === 'string' && typeof transaction.type === 'string' &&
        typeof transaction.quantity_after === 'string')) {
    throw new Error('Unexpected batch transaction history response');
  }
}

export function setup() {
  const { LOAD_ADMIN_USER, LOAD_ADMIN_PASSWORD, LOAD_STAFF_PASSWORD } = __ENV;
  if (!LOAD_ADMIN_USER || !LOAD_ADMIN_PASSWORD || !LOAD_STAFF_PASSWORD) {
    throw new Error('Set LOAD_ADMIN_USER, LOAD_ADMIN_PASSWORD and LOAD_STAFF_PASSWORD');
  }
  const adminCookies = login(LOAD_ADMIN_USER, LOAD_ADMIN_PASSWORD, 'ADMIN');
  ensureStaff(adminCookies, staffUsername, LOAD_STAFF_PASSWORD);
  const staffCookies = login(staffUsername, LOAD_STAFF_PASSWORD, 'STAFF');
  const target = mode === 'account-overlap'
    ? ensureStaff(adminCookies, targetUsername, LOAD_STAFF_PASSWORD)
    : null;
  const overview = setupRequest('GET', '/inventory', null, staffCookies).data;
  const locations = setupRequest('GET', '/inventory/options/locations', null, staffCookies).data.items;
  if (overview.total !== 500 || locations.length !== 6) {
    throw new Error('Expected the NFR-07 seeded inventory');
  }
  const ingredients = overview.items.map(({ ingredient_id: id }) => {
    const { data } = setupRequest('GET', '/inventory/' + id + '/batches', null, staffCookies);
    const firstAvailable = data.items.filter((batch) => !batch.is_depleted &&
      batch.expiry_status !== 'EXPIRED').sort((first, second) =>
      first.expiry_date.localeCompare(second.expiry_date) ||
      first.received_date.localeCompare(second.received_date) ||
      Number(first.id) - Number(second.id))[0];
    if (data.total !== 10 || !firstAvailable) throw new Error('Missing seeded batches for ' + id);
    return { id, batchIds: data.items.map((batch) => batch.id), issueBatchId: firstAvailable.id };
  });
  if (mode === 'smoke') verifyHistoryRoutes(ingredients[0], staffCookies);
  // Keep sample thresholds active even if a measured scenario emits no requests.
  if (thresholds.query_requests) queryMetrics.requests.add(0);
  if (thresholds.issue_successes) successfulIssues.add(0);
  if (thresholds.waste_successes) successfulWastes.add(0);
  return { adminCookies, staffCookies, target, ingredients, locations: locations.map((item) => item.id) };
}

function observe(metrics, response) {
  metrics.requests.add(1);
  metrics.failures.add(response.status !== 200);
  metrics.serverErrors.add(Number(response.status >= 500 && response.status <= 599));
  metrics.duration.add(response.timings.duration);
}

function request(method, path, name, cookies, { body = null, query = false, headers = {} } = {}) {
  const response = http.request(method, api + path, body === null ? null : JSON.stringify(body), {
    cookies,
    headers: { ...jsonHeaders, ...headers },
    tags: { name },
    redirects: 0,
    responseCallback: ok,
  });
  observe(totalMetrics, response);
  observe(endpointMetrics[name], response);
  if (query) observe(queryMetrics, response);
  if (name === 'issue') successfulIssues.add(Number(response.status === 200));
  if (name === 'waste') successfulWastes.add(Number(response.status === 200));
}

function overviewPath(index, location) {
  const statuses = ['NORMAL', 'EXPIRED', 'EXPIRES_TODAY', 'EXPIRING_SOON', 'LOW_STOCK'];
  const status = statuses[Math.floor(index / 4) % statuses.length];
  return [
    ['/inventory', 'overview_all'],
    ['/inventory?location_id=' + location, 'overview_location'],
    ['/inventory?status=' + status, 'overview_status'],
    ['/inventory?search=load-ingredient-00', 'overview_search'],
  ][index % 4];
}

function historyPath(index, ingredient) {
  const batch = ingredient.batchIds[Math.floor(index / 2) % ingredient.batchIds.length];
  return [
    ['/inventory/' + ingredient.id + '/batches', 'batches'],
    ['/inventory/batches/' + batch + '/transactions', 'transactions'],
  ][index % 2];
}

function alertsPath(index, location) {
  const statuses = ['EXPIRED', 'EXPIRES_TODAY', 'EXPIRING_SOON', 'LOW_STOCK'];
  const status = statuses[Math.floor(index / 4) % statuses.length];
  return [
    ['/alerts', 'alerts_all'],
    ['/alerts?status=' + status, 'alerts_status'],
    ['/alerts?location_id=' + location, 'alerts_location'],
    ['/alerts?status=' + status + '&location_id=' + location, 'alerts_combined'],
  ][index % 4];
}

export function query(data) {
  const step = exec.vu.iterationInScenario + exec.vu.idInTest - 1;
  const index = mode === 'mixed' || mode === 'smoke' ? Math.floor(step / 3) : step;
  const ingredient = data.ingredients[step % data.ingredients.length];
  const location = data.locations[step % data.locations.length];
  const kind = mode === 'mixed' || mode === 'smoke'
    ? ['overview', 'history', 'alerts'][step % 3]
    : mode;
  const [path, name] = {
    overview: () => overviewPath(index, location),
    history: () => historyPath(index, ingredient),
    alerts: () => alertsPath(index, location),
  }[kind]();
  group('query', () => request('GET', path, name, data.staffCookies, { query: true }));
  sleep(thinkTime);
}

export function write(data) {
  const step = exec.vu.iterationInScenario + exec.vu.idInTest - 1;
  const ingredient = data.ingredients[step % data.ingredients.length];
  const headers = { 'Idempotency-Key': crypto.randomUUID() };
  // mixed 模式下奇數輪送報廢、偶數輪送領用；其他模式只送領用。
  if (mode === 'mixed' && exec.vu.iterationInScenario % 2 === 1) {
    request('POST', '/waste-records', 'waste', data.staffCookies, {
      body: { batch_id: Number(ingredient.issueBatchId), quantity: '0.001', reason: 'DAMAGED' },
      headers,
    });
  } else {
    request('POST', '/issues', 'issue', data.staffCookies, {
      body: {
        ingredient_id: Number(ingredient.id),
        lines: [{ batch_id: Number(ingredient.issueBatchId), quantity: '0.001' }],
      },
      headers,
    });
  }
  sleep(thinkTime);
}

export function updateEmployee(data) {
  const name = '壓測帳號 ' + (exec.vu.iterationInScenario % 2 + 1);
  request('PATCH', '/employees/' + data.target.id, 'employee_update', data.adminCookies, {
    body: { name, role: 'STAFF', is_active: true },
  });
  sleep(thinkTime);
}

export function handleSummary(data) {
  const { metrics } = data;
  const { load_requests, load_failed, load_duration, query_duration, issue_5xx, waste_5xx } = metrics;
  if (!load_requests) throw new Error('No measured requests');
  const summary = { mode, duration, thinkTime, acceptance, ...(ramp ? { ramp } : {}),
    ...(profile ? { profile, targetVUs: vus } : {}), ...data };
  const display = {
    mode,
    requests: load_requests.values.count,
    failed: load_failed.values.passes,
    failureRate: load_failed.values.rate,
    rps: load_requests.values.rate,
    averageMs: load_duration.values.avg,
    queryP95Ms: query_duration?.values['p(95)'],
    issueServerErrors: issue_5xx?.values.count,
    wasteServerErrors: waste_5xx?.values.count,
  };
  return { [output]: JSON.stringify(summary, null, 2) + '\n', stdout: JSON.stringify(display) + '\n' };
}
