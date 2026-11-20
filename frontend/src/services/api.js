// // // import axios from 'axios';
// // //
// // // const api = axios.create({
// // //   baseURL: '/api',
// // // });
// // //
// // // export const getProducts = () => api.get('/products');
// // // export const createProduct = (data) => api.post('/products', data);
// // // export const updateProduct = (id, data) => api.put(`/products/${id}`, data);
// // // export const deleteProduct = (id) => api.delete(`/products/${id}`);
// //
// //
// // import axios from 'axios';
// //
// // const api = axios.create({
// //   baseURL: '/api',
// // });
// //
// // function currentUserId() {
// //   try {
// //     const user = JSON.parse(localStorage.getItem('epaper_user') || 'null');
// //     return user?.id ?? null;
// //   } catch {
// //     return null;
// //   }
// // }
// //
// // export const getProducts = () => {
// //   const userId = currentUserId();
// //   return api.get('/products', {
// //     params: userId != null ? { user_id: userId } : {},
// //   });
// // };
// //
// // export const createProduct = (data) => {
// //   const userId = currentUserId();
// //   return api.post('/products', {
// //     ...data,
// //     user_id: data?.user_id ?? userId,
// //   });
// // };
// //
// // export const updateProduct = (id, data) => api.put(`/products/${id}`, data);
// //
// // export const deleteProduct = (id) => api.delete(`/products/${id}`);
//
//
// import axios from 'axios';
//
// const api = axios.create({
//   baseURL: '/api',
// });
//
// function currentUserId() {
//   try {
//     const user = JSON.parse(localStorage.getItem('epaper_user') || 'null');
//     return user?.id ?? null;
//   } catch {
//     return null;
//   }
// }
//
// export const getProducts = () => {
//   const userId = currentUserId();
//   return api.get('/products', {
//     params: userId != null ? { user_id: userId } : {},
//   });
// };
//
// export const createProduct = (data) => {
//   const userId = currentUserId();
//   return api.post('/products', {
//     ...data,
//     user_id: data?.user_id ?? userId,
//   });
// };
//
// export const updateProduct = (id, data) => {
//   return api.put(`/products/${id}`, data);
// };
//
// export const deleteProduct = (id) => {
//   return api.delete(`/products/${id}`);
// };
//
// export default api;


import axios from 'axios';

const api = axios.create({
  baseURL: '/api',
});

function currentUserId() {
  try {
    const user = JSON.parse(localStorage.getItem('epaper_user') || 'null');
    return user?.id ?? null;
  } catch {
    return null;
  }
}

export const getProducts = () => {
  const userId = currentUserId();
  return api.get('/products', {
    params: userId != null ? { user_id: userId } : {},
  });
};

export const createProduct = (data) => {
  const userId = currentUserId();
  return api.post('/products', {
    ...data,
    user_id: data?.user_id ?? userId,
  });
};

export const updateProduct = (id, data) => api.put(`/products/${id}`, data);

export const deleteProduct = (id) => api.delete(`/products/${id}`);