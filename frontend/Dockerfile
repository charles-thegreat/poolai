FROM node:24 as build

# Accept a build argument
# Set it as an environment variable for the build process
ENV VITE_ENV=${VITE_ENV}



WORKDIR /app

COPY package*.json ./
RUN npm install
#debug
RUN echo "Building with API URL: ${REACT_APP_BACKEND_API_URL}"
RUN echo "Building with Shop Code: ${REACT_APP_SHOP_CODE}"
RUN echo "Building with Environment: ${REACT_APP_ENV}"
COPY . .
RUN npm run build

FROM nginx:alpine
# Add envsubst for runtime environment variables
RUN apk add --no-cache gettext
COPY --from=build /app/build /usr/share/nginx/html
# Copy custom nginx configuration (optional)
# this is necessary to serve all subroutes of the react app
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["/bin/sh", "-c", "nginx -g 'daemon off;'"]