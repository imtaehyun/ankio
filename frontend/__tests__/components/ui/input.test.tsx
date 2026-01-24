import React from 'react'
import { render, screen, fireEvent } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { Input } from '@/components/ui/input'

describe('Input Component', () => {
  it('renders input element', () => {
    render(<Input placeholder="Enter text" />)
    const input = screen.getByPlaceholderText('Enter text')
    expect(input).toBeInTheDocument()
  })

  it('accepts and displays typed text', async () => {
    const user = userEvent.setup()
    render(<Input placeholder="Type here" />)

    const input = screen.getByPlaceholderText('Type here') as HTMLInputElement
    await user.type(input, 'Hello World')

    expect(input.value).toBe('Hello World')
  })

  it('handles onChange event', async () => {
    const handleChange = jest.fn()
    const user = userEvent.setup()

    render(<Input onChange={handleChange} placeholder="Type here" />)
    const input = screen.getByPlaceholderText('Type here')

    await user.type(input, 'Test')

    expect(handleChange).toHaveBeenCalled()
  })

  it('can be disabled', () => {
    render(<Input disabled placeholder="Disabled input" />)
    const input = screen.getByPlaceholderText('Disabled input')

    expect(input).toBeDisabled()
  })

  it('applies custom className', () => {
    render(<Input className="custom-input" placeholder="Custom" />)
    const input = screen.getByPlaceholderText('Custom')

    expect(input).toHaveClass('custom-input')
  })

  it('supports different input types', () => {
    const { rerender } = render(<Input type="email" placeholder="Email" />)
    let input = screen.getByPlaceholderText('Email')
    expect(input).toHaveAttribute('type', 'email')

    rerender(<Input type="password" placeholder="Password" />)
    input = screen.getByPlaceholderText('Password')
    expect(input).toHaveAttribute('type', 'password')

    rerender(<Input type="number" placeholder="Number" />)
    input = screen.getByPlaceholderText('Number')
    expect(input).toHaveAttribute('type', 'number')
  })

  it('forwards ref correctly', () => {
    const ref = React.createRef<HTMLInputElement>()
    render(<Input ref={ref} defaultValue="Test Value" />)

    expect(ref.current).toBeInstanceOf(HTMLInputElement)
    expect(ref.current?.value).toBe('Test Value')
  })

  it('supports required attribute', () => {
    render(<Input required placeholder="Required field" />)
    const input = screen.getByPlaceholderText('Required field')

    expect(input).toHaveAttribute('required')
  })

  it('supports maxLength attribute', async () => {
    const user = userEvent.setup()
    render(<Input maxLength={5} placeholder="Max 5 chars" />)

    const input = screen.getByPlaceholderText('Max 5 chars') as HTMLInputElement
    await user.type(input, '123456789')

    expect(input.value).toHaveLength(5)
  })

  it('handles onFocus and onBlur events', () => {
    const handleFocus = jest.fn()
    const handleBlur = jest.fn()

    render(
      <Input
        onFocus={handleFocus}
        onBlur={handleBlur}
        placeholder="Focus test"
      />
    )

    const input = screen.getByPlaceholderText('Focus test')

    fireEvent.focus(input)
    expect(handleFocus).toHaveBeenCalledTimes(1)

    fireEvent.blur(input)
    expect(handleBlur).toHaveBeenCalledTimes(1)
  })

  it('supports autoComplete attribute', () => {
    render(<Input autoComplete="email" placeholder="Email" />)
    const input = screen.getByPlaceholderText('Email')

    expect(input).toHaveAttribute('autoComplete', 'email')
  })

  it('applies default styling classes', () => {
    render(<Input placeholder="Default styling" />)
    const input = screen.getByPlaceholderText('Default styling')

    expect(input).toHaveClass('flex', 'h-9', 'w-full', 'rounded-md')
  })
})