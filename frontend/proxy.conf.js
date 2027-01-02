// Sends /api to the local backend. Set API_PORT to use another one, such as a demo copy.
const port = process.env.API_PORT || 8000;

module.exports = {
  '/api': { target: `http://127.0.0.1:${port}`, secure: false },
};
