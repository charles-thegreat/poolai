import axios from 'axios';

const getCurrentTenant = () => {
  const hostParts = window.location.hostname.split('.');
  // Handle localhost (fallback to 'public' or your default tenant)
  return hostParts[0] === 'localhost' ? 'public' : hostParts[0];
};

const api = axios.create({
  baseURL: (() => {
    // let tenant = getCurrentTenant();
    if (process.env.VITE_ENV === 'dev') {
    //   if (tenant == 'test') {
    //     tenant = 'test.inksuite';
    //   }
      return `https://chat.dev.usetz.com/api/`;
    } else if (process.env.REACT_APP_ENV === 'prod') {
      return `https://chat.usetz.com/api/`;
    } else {
      return `http://localhost:8000/api/`;
    }
  })(),
  headers: {
    'Content-Type': 'application/json',
  },
});