import { createRoot } from "react-dom/client";
import { createBrowserRouter } from "react-router";
import { RouterProvider } from "react-router/dom";
import { Status } from "./Status";
import "./style.css";

const router = createBrowserRouter([{ path: "/", Component: Status }]);
createRoot(document.getElementById("root")!).render(
  <RouterProvider router={router} />,
);
