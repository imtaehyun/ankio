import { Page } from '@playwright/test'

export class AuthHelper {
  constructor(private page: Page) {}

  async login(email: string, password: string) {
    await this.page.goto('/auth/login')
    await this.page.fill('[name="email"]', email)
    await this.page.fill('[name="password"]', password)
    await this.page.click('button[type="submit"]')
    await this.page.waitForURL('/dashboard')
  }

  async logout() {
    await this.page.click('[data-testid="user-menu"]')
    await this.page.click('text=Logout')
    await this.page.waitForURL('/')
  }

  async register(userData: {
    email: string
    username: string
    password: string
    fullName: string
  }) {
    await this.page.goto('/auth/register')
    await this.page.fill('[name="email"]', userData.email)
    await this.page.fill('[name="username"]', userData.username)
    await this.page.fill('[name="password"]', userData.password)
    await this.page.fill('[name="confirmPassword"]', userData.password)
    await this.page.fill('[name="fullName"]', userData.fullName)
    await this.page.click('button[type="submit"]')
  }

  async resetPassword(email: string) {
    await this.page.goto('/auth/forgot-password')
    await this.page.fill('[name="email"]', email)
    await this.page.click('button[type="submit"]')
  }

  async changePassword(currentPassword: string, newPassword: string) {
    await this.page.goto('/settings/security')
    await this.page.fill('[name="currentPassword"]', currentPassword)
    await this.page.fill('[name="newPassword"]', newPassword)
    await this.page.fill('[name="confirmNewPassword"]', newPassword)
    await this.page.click('button:has-text("Change Password")')
  }

  async isLoggedIn(): Promise<boolean> {
    try {
      await this.page.waitForSelector('[data-testid="user-menu"]', { timeout: 1000 })
      return true
    } catch {
      return false
    }
  }

  async getAccessToken(): Promise<string | null> {
    return await this.page.evaluate(() => {
      return localStorage.getItem('access_token')
    })
  }

  async setAccessToken(token: string) {
    await this.page.evaluate((token) => {
      localStorage.setItem('access_token', token)
    }, token)
  }

  async clearSession() {
    await this.page.evaluate(() => {
      localStorage.clear()
      sessionStorage.clear()
    })
  }
}