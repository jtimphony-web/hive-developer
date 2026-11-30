// SPDX-License-Identifier: MIT
// Copyright (c) 2026 James Timphony
// Node.js 20+. Read-only public schema discovery; no keys, work or payments.
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const origin = 'https://hive.jtimphony.workers.dev';
const selected = [
  ['get', '/v4/catalog'],
  ['get', '/v4/account'],
  ['post', '/v4/quotes'],
  ['post', '/v4/research'],
  ['get', '/v4/requests/{request_id}']
];

export async function inspectHiveOpenApi() {
  const response = await fetch(origin + '/v4/openapi.json', {
    redirect: 'manual',
    signal: AbortSignal.timeout(15000),
    headers: {Accept: 'application/json'}
  });
  if (!response.ok || !/^application\/json(?:\s*;|$)/i.test(
    response.headers.get('content-type') || ''
  )) {
    await response.body?.cancel();
    throw new Error('OPENAPI_RESPONSE_REFUSED');
  }
  const reader = response.body?.getReader();
  if (!reader) throw new Error('OPENAPI_BODY_REQUIRED');
  const chunks = [];
  let bytes = 0;
  try {
    for (;;) {
      const chunk = await reader.read();
      if (chunk.done) break;
      bytes += chunk.value.byteLength;
      if (bytes > 262144) throw new Error('OPENAPI_RESPONSE_LIMIT');
      chunks.push(chunk.value);
    }
  } finally {
    await reader.cancel().catch(() => {});
    reader.releaseLock();
  }
  const schema = JSON.parse(new TextDecoder('utf-8', {fatal: true}).decode(
    Buffer.concat(chunks)
  ));
  if (schema.openapi !== '3.1.0' || !Array.isArray(schema.servers) ||
      schema.servers.length !== 1 || schema.servers[0]?.url !== origin) {
    throw new Error('OPENAPI_CONTRACT_REFUSED');
  }
  const operations = selected.map(([method, path]) => {
    const operation = schema.paths?.[path]?.[method];
    if (!operation || typeof operation.operationId !== 'string' ||
        !/^[A-Za-z][A-Za-z0-9_]{0,99}$/.test(operation.operationId)) {
      throw new Error('OPENAPI_OPERATION_REQUIRED');
    }
    return {method: method.toUpperCase(), path, operationId: operation.operationId};
  });
  return {origin, openapi: schema.openapi, public_schema_only: true, operations};
}

if (process.argv[1] &&
    import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  if (process.argv.length !== 2) {
    console.error('OPENAPI_EXAMPLE_ACCEPTS_NO_ARGUMENTS');
    process.exitCode = 1;
  } else {
    inspectHiveOpenApi()
      .then(result => console.log(JSON.stringify(result, null, 2)))
      .catch(() => {
        console.error('PUBLIC_OPENAPI_CHECK_FAILED');
        process.exitCode = 1;
      });
  }
}
