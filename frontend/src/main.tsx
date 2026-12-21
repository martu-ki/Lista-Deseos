import { createRoot } from "react-dom/client";
import { createBrowserRouter } from "react-router";
import { RouterProvider } from "react-router/dom";
import { App } from "./App";
import "./style.css";

const router = createBrowserRouter([{ path: "*", Component: App }]);
createRoot(document.getElementById("root")!).render(
  <RouterProvider router={router} />,
);
