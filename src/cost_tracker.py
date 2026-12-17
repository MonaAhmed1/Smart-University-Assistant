"""Token usage and estimated cost."""


def calculate_cost(input_tokens, output_tokens, input_price, output_price):
    """Prices are per 1,000,000 tokens."""
    if min(input_tokens, output_tokens, input_price, output_price) < 0:
        raise ValueError("Tokens and prices cannot be negative")
    return (input_tokens * input_price + output_tokens * output_price) / 1_000_000


class CostTracker:
    def __init__(self, input_price=0.0, output_price=0.0):
        self.input_price, self.output_price = input_price, output_price
        self.input_tokens = self.output_tokens = self.last_tokens = 0

    def start_interaction(self):
        self.last_tokens = 0

    def add(self, input_tokens, output_tokens):
        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.last_tokens += input_tokens + output_tokens

    @property
    def total_tokens(self):
        return self.input_tokens + self.output_tokens

    @property
    def cost(self):
        return calculate_cost(self.input_tokens, self.output_tokens,
                              self.input_price, self.output_price)
