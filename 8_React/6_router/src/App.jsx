import React from "react";
import Root from "./pages/Root"
import Home from "./pages/Home"
import Videos from "./pages/Videos"
import {createBrowserRouter, RouterProvider } from "react-router-dom"
import NotFound from "./pages/NotFound"
import VideoDetail from "./pages/VideoDetail";


//라우터 만들기
const router = createBrowserRouter([
  {
    // /만 들어가면 root만 보여줌
    path: "/",
    element: <Root/>,
    errorElement: <NotFound/>,
    // 루트를 먼저 접하고 어떤 페이지를 접할지 몰라서 추가 / 첫페이지가 됨
    children: [
      {index: true, element: <Home/>},
      // 루트를 통과해 경로 이동 -> 메뉴 내용이 다 보임
      {path: "videos", element: <Videos/>},
      {path: "videos/:videoId", element: <VideoDetail/>}
    ]
  },
  {
    path:"/videos",
    element: <Videos/>
  }
])


function App() {
  return(
    <>
      <RouterProvider router={router}></RouterProvider>
    </>
  )
}

export default App