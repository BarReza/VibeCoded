"""
TUI Calculator - A cool, clickable calculator for the Windows Command Line
Built with Python's Textual library

Author: Beginner-friendly implementation
"""

from textual.app import App, ComposeResult
from textual.widgets import Button, Label, Footer
from textual.containers import Container, Grid


class CalculatorApp(App):
    """
    Main Calculator Application
    
    This TUI calculator features:
    - Clickable buttons for all calculator functions
    - Blue numbers, orange operators, red clear button
    - Blocky, modern styling with heavy borders
    - Full calculator logic (add, subtract, multiply, divide)
    - Ability to enter negative numbers (+/- button)
    - Footer with quit option
    """
    
    # Define key bindings for the app
    BINDINGS = [
        ("q", "quit", "Quit"),
    ]
    
    # CSS styles for the calculator - defines the "Blocky" modern look
    CSS = """
    /* Main app container - dark background */
    CalculatorApp {
        background: $surface;
        align: center middle;
    }
    
    /* The calculator container with heavy white border */
    #calculator {
        border: heavy white;
        background: $panel;
        width: 40;
        height: auto;
        padding: 1;
    }
    
    /* Display area styling */
    #display {
        width: 100%;
        height: 3;
        background: $surface;
        border: heavy white;
        content-align: center middle;
        text-style: bold;
        color: $text;
    }
    
    /* Button grid layout */
    #buttons {
        width: 100%;
        height: auto;
        grid-size: 4;
        grid-gutter: 1 1;
        margin-top: 1;
    }
    
    /* Number buttons (0-9, .) - Blue styling */
    .number {
        background: #1e3a5f;
        color: #4fc3f7;
        border: solid white;
    }
    .number:hover {
        background: #2e5a8f;
    }
    .number:focus {
        background: #0d2840;
    }
    
    /* Operator buttons (+, -, *, /) - Orange styling */
    .operator {
        background: #5f3a1e;
        color: #ffb74d;
        border: solid white;
    }
    .operator:hover {
        background: #8f5a2e;
    }
    .operator:focus {
        background: #402a0d;
    }
    
    /* Equals button (=) - Bright orange/yellow styling */
    .equals {
        background: #ff6f00;
        color: white;
        border: solid white;
    }
    .equals:hover {
        background: #ff8f00;
    }
    .equals:focus {
        background: #e65100;
    }
    
    /* Clear button (C) - Red styling */
    .clear {
        background: #5f1e1e;
        color: #ef5350;
        border: solid white;
    }
    .clear:hover {
        background: #8f2e2e;
    }
    .clear:focus {
        background: #400d0d;
    }
    
    /* +/- button for negative numbers - Purple styling */
    .negate {
        background: #4a1e5f;
        color: #ce93d8;
        border: solid white;
    }
    .negate:hover {
        background: #6a2e8f;
    }
    .negate:focus {
        background: #2a0d40;
    }
    """
    
    # Calculator state variables
    current_value = ""      # What the user is currently typing
    first_operand = None   # First number in the calculation
    operator = None        # Current operator (+, -, *, /)
    waiting_for_second = False  # Flag to know if we're waiting for second number
    
    def compose(self) -> ComposeResult:
        """Create the UI layout - display area and button grid."""
        
        with Container(id="calculator"):
            # Display area at the top - simple Label widget
            yield Label("0", id="display")
            
            # Button grid - 4 columns
            with Grid(id="buttons"):
                # Row 1: +/-, empty, empty, /
                yield Button("+/-", id="btn-negate", classes="negate")
                yield Button("", id="btn-empty2", classes="number")  # Empty spacer
                yield Button("", id="btn-empty3", classes="number")  # Empty spacer
                yield Button("/", id="btn-divide", classes="operator")
                
                # Row 2: 7, 8, 9, + 
                yield Button("7", id="btn-7", classes="number")
                yield Button("8", id="btn-8", classes="number")
                yield Button("9", id="btn-9", classes="number")
                yield Button("+", id="btn-add", classes="operator")
                
                # Row 3: 4, 5, 6, -
                yield Button("4", id="btn-4", classes="number")
                yield Button("5", id="btn-5", classes="number")
                yield Button("6", id="btn-6", classes="number")
                yield Button("-", id="btn-subtract", classes="operator")
                
                
                # Row 4: 1, 2, 3, empty 
                yield Button("1", id="btn-1", classes="number")
                yield Button("2", id="btn-2", classes="number")
                yield Button("3", id="btn-3", classes="number")
                yield Button("*", id="btn-multiply", classes="operator")
                
                
                # Row 5: 0, . (decimal point), C, =
                yield Button("0", id="btn-0", classes="number")
                yield Button(".", id="btn-decimal", classes="number")
                yield Button("C", id="btn-clear", classes="clear")
                yield Button("=", id="btn-equals", classes="equals")
        
        # Add the footer with quit option
        yield Footer()
                
    
    def update_display(self) -> None:
        """
        Update the display with current value.
        This method updates the Label widget to show what the user is typing.
        """
        display = self.query_one("#display", Label)
        
        # If no value yet, show "0"
        if not self.current_value:
            display.update("0")
        else:
            display.update(self.current_value)
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """
        Handle button clicks - this is the main event handler!
        
        This method catches clicks from ALL buttons and routes them
        based on which button was pressed. We identify buttons by their 'id'.
        
        Button IDs:
        - Number buttons: btn-0 through btn-9, btn-decimal
        - Operator buttons: btn-add, btn-subtract, btn-multiply, btn-divide
        - Special buttons: btn-clear, btn-equals, btn-negate
        """
        
        # Get the button ID to know which button was clicked
        button_id = event.button.id
        
        # =========================================================================
        # NUMBER BUTTONS: Append digits to the current number
        # =========================================================================
        if button_id in ["btn-0", "btn-1", "btn-2", "btn-3", "btn-4", 
                         "btn-5", "btn-6", "btn-7", "btn-8", "btn-9",
                         "btn-decimal"]:
            
            # Extract the digit/character from the button label
            digit = str(event.button.label)  # e.g., "7" from the "7" button
            
            # If we were waiting for second operand, start fresh
            if self.waiting_for_second:
                self.current_value = ""
                self.waiting_for_second = False
            
            # Handle decimal point - only one allowed per number
            if digit == ".":
                if "." in self.current_value:
                    return  # Already has decimal, ignore
                if not self.current_value:
                    digit = "0."  # Start with "0." if empty
            
            # Append the digit to current value
            self.current_value += digit
            self.update_display()
        
        # =========================================================================
        # +/- BUTTON: Toggle the sign of the current number
        # =========================================================================
        elif button_id == "btn-negate":
            self.toggle_sign()
        
        # =========================================================================
        # OPERATOR BUTTONS: Store first operand and wait for second
        # =========================================================================
        elif button_id in ["btn-add", "btn-subtract", "btn-multiply", "btn-divide"]:
            
            # Map button IDs to actual operators
            operator_map = {
                "btn-add": "+",
                "btn-subtract": "-", 
                "btn-multiply": "*",
                "btn-divide": "/"
            }
            
            # If there's a previous operation pending, calculate it first
            if self.first_operand is not None and self.current_value and not self.waiting_for_second:
                self.calculate_result()
            
            # Store current value as first operand
            if self.current_value:
                self.first_operand = float(self.current_value)
            
            # Store the operator
            self.operator = operator_map[button_id]
            
            # Wait for second number
            self.waiting_for_second = True
            self.current_value = ""
            
        # =========================================================================
        # EQUALS BUTTON: Calculate the final result
        # =========================================================================
        elif button_id == "btn-equals":
            self.calculate_result()
            
        # =========================================================================
        # CLEAR BUTTON: Reset everything
        # =========================================================================
        elif button_id == "btn-clear":
            self.clear_calculator()
    
    def toggle_sign(self) -> None:
        """
        Toggle the sign of the current number.
        Changes positive to negative and vice versa.
        """
        # If there's no current value, do nothing
        if not self.current_value:
            return
        
        # If current value is negative, remove the minus sign
        if self.current_value.startswith("-"):
            self.current_value = self.current_value[1:]
        # Otherwise, add a minus sign
        else:
            self.current_value = "-" + self.current_value
        
        self.update_display()
    
    def calculate_result(self) -> None:
        """
        Perform the calculation when equals is pressed.
        Takes first_operand, operator, and current_value and computes result.
        """
        # Need both operands to calculate
        if self.first_operand is None or not self.current_value or self.operator is None:
            return
        
        try:
            # Get the second operand
            second_operand = float(self.current_value)
            
            # Perform calculation based on operator
            if self.operator == "+":
                result = self.first_operand + second_operand
            elif self.operator == "-":
                result = self.first_operand - second_operand
            elif self.operator == "*":
                result = self.first_operand * second_operand
            elif self.operator == "/":
                if second_operand == 0:
                    self.current_value = "Error: Div by 0"
                    self.update_display()
                    return
                result = self.first_operand / second_operand
            else:
                return
            
            # Format result - remove decimal if whole number
            if result == int(result):
                self.current_value = str(int(result))
            else:
                self.current_value = str(result)
            
            # Update display and reset state
            self.update_display()
            self.first_operand = None
            self.operator = None
            self.waiting_for_second = False
            
        except Exception as e:
            # Handle any calculation errors
            self.current_value = "Error"
            self.update_display()
            self.first_operand = None
            self.operator = None
            self.waiting_for_second = False
    
    def clear_calculator(self) -> None:
        """
        Reset all calculator state to initial values.
        Called when C (Clear) button is pressed.
        """
        self.current_value = ""
        self.first_operand = None
        self.operator = None
        self.waiting_for_second = False
        self.update_display()
    
    def action_quit(self) -> None:
        """Quit the application."""
        self.exit()


# This is the entry point - runs when you execute "python calculator.py"
if __name__ == "__main__":
    app = CalculatorApp()
    app.run()
