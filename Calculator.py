import tkinter as tk
from tkinter import messagebox
import math


class Calculator(tk.Tk):
	def __init__(self):
		super().__init__()
		self.title('Calculator')
		self.resizable(False, False)

		self.expression = ''
		self.entry_var = tk.StringVar()

		entry = tk.Entry(self, textvariable=self.entry_var, font=('Segoe UI', 20), bd=10, relief=tk.RIDGE, justify='right')
		entry.grid(row=0, column=0, columnspan=4, padx=8, pady=8, sticky='we')
		entry.focus_set()

		buttons = [
			('C', 1, 0), ('←', 1, 1), ('%', 1, 2), ('/', 1, 3),
			('7', 2, 0), ('8', 2, 1), ('9', 2, 2), ('*', 2, 3),
			('4', 3, 0), ('5', 3, 1), ('6', 3, 2), ('-', 3, 3),
			('1', 4, 0), ('2', 4, 1), ('3', 4, 2), ('+', 4, 3),
			('±', 5, 0), ('0', 5, 1), ('.', 5, 2), ('=', 5, 3),
		]

		for (text, r, c) in buttons:
			action = (lambda t=text: self.on_button(t))
			btn = tk.Button(self, text=text, width=5, height=2, font=('Segoe UI', 14), command=action)
			btn.grid(row=r, column=c, padx=4, pady=4, sticky='nsew')

		for i in range(4):
			self.grid_columnconfigure(i, weight=1)

		# Key bindings
		self.bind('<Return>', lambda e: self.on_button('='))
		self.bind('<KP_Enter>', lambda e: self.on_button('='))
		self.bind('<BackSpace>', lambda e: self.on_button('←'))
		self.bind('<Escape>', lambda e: self.on_button('C'))

	def on_button(self, key):
		if key == 'C':
			self.clear()
		elif key == '←':
			self.backspace()
		elif key == '=':
			self.calculate()
		elif key == '±':
			self.plus_minus()
		elif key == '%':
			self.percent()
		else:
			self.append(key)

	def append(self, ch):
		self.expression += str(ch)
		self.entry_var.set(self.expression)

	def clear(self):
		self.expression = ''
		self.entry_var.set(self.expression)

	def backspace(self):
		self.expression = self.expression[:-1]
		self.entry_var.set(self.expression)

	def plus_minus(self):
		if not self.expression:
			return
		try:
			val = float(self.safe_eval(self.expression))
			val = -val
			self.expression = str(val)
			# remove trailing .0 for integers
			if self.expression.endswith('.0'):
				self.expression = self.expression[:-2]
			self.entry_var.set(self.expression)
		except Exception:
			messagebox.showerror('Error', 'Invalid input')

	def percent(self):
		if not self.expression:
			return
		try:
			val = float(self.safe_eval(self.expression)) / 100.0
			self.expression = str(val)
			if self.expression.endswith('.0'):
				self.expression = self.expression[:-2]
			self.entry_var.set(self.expression)
		except Exception:
			messagebox.showerror('Error', 'Invalid input')

	def calculate(self):
		if not self.expression:
			return
		try:
			result = self.safe_eval(self.expression)
			# Format result nicely
			if isinstance(result, float) and result.is_integer():
				result = int(result)
			self.expression = str(result)
			self.entry_var.set(self.expression)
		except Exception:
			messagebox.showerror('Error', 'Invalid expression')

	def safe_eval(self, expr):
		# Simple safety: only allow digits, operators, parentheses, decimal point and math names
		allowed_chars = '0123456789+-*/(). '
		for ch in expr:
			if ch.isalpha():
				# allow math functions like sin, cos, sqrt
				pass
			elif ch not in allowed_chars:
				raise ValueError('Invalid character')

		# allow math functions from math module by exposing them in a restricted dict
		allowed_names = {k: getattr(math, k) for k in dir(math) if not k.startswith('_')}
		allowed_names['abs'] = abs
		# Replace unicode division/multiplication characters if present
		expr = expr.replace('×', '*').replace('÷', '/')
		# Evaluate in restricted namespace
		return eval(expr, {'__builtins__': None}, allowed_names)


if __name__ == '__main__':
	app = Calculator()
	app.mainloop()

print("Welcome to the calculator!")
