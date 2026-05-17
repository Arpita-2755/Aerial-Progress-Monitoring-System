import { createContext, useContext, useEffect, useMemo, useState } from "react";

import { api } from "../api/client";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get("/api/auth/me")
      .then((response) => setUser(response.data.user))
      .finally(() => setLoading(false));
  }, []);

  const value = useMemo(
    () => ({
      user,
      loading,
      login: async (email, password) => {
        const response = await api.post("/api/auth/login", { email, password });
        setUser(response.data.user);
        return response.data.user;
      },
      register: async (payload) => {
        const response = await api.post("/api/auth/register", payload);
        setUser(response.data.user);
        return response.data.user;
      },
      logout: async () => {
        await api.post("/api/auth/logout");
        setUser(null);
      },
      refresh: async () => {
        const response = await api.get("/api/auth/me");
        setUser(response.data.user);
      },
    }),
    [user, loading],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
