import createClient from "openapi-fetch";
import type { paths } from "../../../packages/contracts/schema";
export const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export const api = createClient<paths>({ baseUrl: apiUrl });
export const auth = (token: string) => ({ Authorization: `Bearer ${token}` });
