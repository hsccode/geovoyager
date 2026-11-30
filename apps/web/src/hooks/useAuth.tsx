import { createContext, useContext, useState, type ReactNode } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { api, tokenStore } from '../lib/api'
import type { Token, User } from '../lib/types'

interface AuthContextValue {
  user: User | null
  isAuthenticated: boolean
  login: (email: string, password: string) => Promise<void>
  register: (email: string, password: string, fullName?: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const qc = useQueryClient()
  // 简单起见：登录成功后把用户信息一并缓存，token 存在 localStorage
  const [user, setUser] = useState<User | null>(() => {
    const raw = sessionStorage.getItem('geovoyager_user')
    return raw ? (JSON.parse(raw) as User) : null
  })

  const login = useMutation({
    mutationFn: async ({ email, password }: { email: string; password: string }) => {
      const token = await api.post<Token>('/auth/login', { email, password })
      tokenStore.set(token.access_token)
      const me = await api.get<User>('/auth/me')
      return me
    },
    onSuccess: (me) => {
      sessionStorage.setItem('geovoyager_user', JSON.stringify(me))
      setUser(me)
    },
  })

  const register = useMutation({
    mutationFn: async ({
      email,
      password,
      full_name,
    }: {
      email: string
      password: string
      full_name?: string
    }) => {
      await api.post<User>('/auth/register', { email, password, full_name })
      const token = await api.post<Token>('/auth/login', { email, password })
      tokenStore.set(token.access_token)
      return api.get<User>('/auth/me')
    },
    onSuccess: (me) => {
      sessionStorage.setItem('geovoyager_user', JSON.stringify(me))
      setUser(me)
    },
  })

  const logout = () => {
    tokenStore.clear()
    sessionStorage.removeItem('geovoyager_user')
    setUser(null)
    qc.clear()
  }

  void login // mutation 对象本身即函数式调用的载体，见下方 value
  void register

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: user !== null,
        login: async (email, password) => {
          await login.mutateAsync({ email, password })
        },
        register: async (email, password, fullName) => {
          await register.mutateAsync({ email, password, full_name: fullName })
        },
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
