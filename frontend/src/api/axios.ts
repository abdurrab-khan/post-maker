import { Axios } from "axios";

const axios = new Axios({
  baseURL: process.env.NEXT_PUBLIC_API_URL,
});

export default axios;
