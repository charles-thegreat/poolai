FROM node:24 as build

# Accept a build argument
# Set it as an environment variable for the build process
ARG ENVIRONMENT
ENV VITE_ENV=${ENVIRONMENT}
RUN echo "Building with Environment: ${VITE_ENV}"




WORKDIR /app

COPY package*.json ./
RUN npm install
#debug

COPY . .
RUN npm run build

FROM nginx:alpine
# Copy your built frontend
COPY --from=build /app/dist /usr/share/nginx/html

# Change nginx.conf to listen on 81 instead of 80
RUN sed -i 's/listen\s\+80;/listen 81;/g' /etc/nginx/conf.d/default.conf

EXPOSE 81

CMD ["/bin/sh", "-c", "nginx -g 'daemon off;'"]