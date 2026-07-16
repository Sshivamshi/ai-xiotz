export class ApiError extends Error {
  status: number
  data: unknown

  constructor(message: string, status: number, data: unknown) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
  }
}

type ApiOptions = Omit<RequestInit, 'body'> & {
  body?: unknown
}

export async function api<T = unknown>(path: string, options: ApiOptions = {}): Promise<T> {
  const { body, headers, ...rest } = options
  const opts: RequestInit = {
    credentials: 'include',
    headers: {
      'Content-Type': 'application/json',
      ...(headers || {}),
    },
    ...rest,
  }

  if (body !== undefined && !(body instanceof FormData)) {
    opts.body = typeof body === 'string' ? body : JSON.stringify(body)
  } else if (body instanceof FormData) {
    opts.body = body
    const h = new Headers(opts.headers)
    h.delete('Content-Type')
    opts.headers = h
  }

  const res = await fetch(path, opts)
  const contentType = res.headers.get('content-type') || ''
  let data: unknown = null
  if (contentType.includes('application/json')) {
    data = await res.json()
  } else {
    data = await res.text()
  }

  if (!res.ok) {
    const detail =
      data && typeof data === 'object' && data !== null && 'detail' in data
        ? (data as { detail: unknown }).detail
        : typeof data === 'string'
          ? data
          : 'Request failed'
    const message = typeof detail === 'string' ? detail : JSON.stringify(detail)
    throw new ApiError(message, res.status, data)
  }

  return data as T
}
