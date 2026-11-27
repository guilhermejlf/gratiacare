FROM node:24.15.0-alpine@sha256:d1b3b4da11eefd5941e7f0b9cf17783fc99d9c6fc34884a665f40a06dbdfc94f

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

COPY index.html vite.config.js eslint.config.js .prettierrc ./
COPY src ./src
COPY tests ./tests

EXPOSE 5173

CMD ["npm", "run", "dev"]
