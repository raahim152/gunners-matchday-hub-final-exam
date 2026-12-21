# Express REST API
FROM node:22-alpine

WORKDIR /app
ENV NODE_ENV=production

# Install dependencies first so Docker can cache this layer
COPY package*.json ./
RUN npm ci --omit=dev

COPY server.js ./

# Do not run as root
USER node

EXPOSE 3000
CMD ["node", "server.js"]
