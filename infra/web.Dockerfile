FROM node:24-bookworm-slim
WORKDIR /app
COPY apps/web/package*.json ./apps/web/
WORKDIR /app/apps/web
RUN npm ci
COPY apps/web ./
COPY packages /app/packages
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build
USER node
CMD ["node", "node_modules/next/dist/bin/next", "start", "--hostname", "0.0.0.0"]
