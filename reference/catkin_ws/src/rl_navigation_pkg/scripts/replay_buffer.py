import numpy as np


class ReplayBuffer:
    """Replay Buffer for storing and sampling experiences"""

    def __init__(self, max_size, input_shape, n_actions):
        self.mem_size = max_size
        self.mem_cntr = 0

        # Handle both tuple and integer input_shape
        if isinstance(input_shape, int):
            state_shape = (input_shape,)
        else:
            state_shape = input_shape

        self.state_memory = np.zeros((self.mem_size, *state_shape))
        self.new_state_memory = np.zeros((self.mem_size, *state_shape))
        self.action_memory = np.zeros((self.mem_size, n_actions))
        self.reward_memory = np.zeros(self.mem_size)
        self.terminal_memory = np.zeros(self.mem_size, dtype=np.float32)

    def store_transition(self, state, action, reward, state_, done):
        """Store a transition in the buffer"""
        index = self.mem_cntr % self.mem_size
        print(f"DEBUG STORE: index={index}, state shape={state.shape}, state_ shape={state_.shape}")
        print(f"DEBUG STORE: new_state_memory shape={self.new_state_memory.shape}")
        self.state_memory[index] = state
        self.new_state_memory[index] = state_
        self.action_memory[index] = action
        self.reward_memory[index] = reward
        self.terminal_memory[index] = done
        self.mem_cntr += 1

    def sample_buffer(self, batch_size):
        """Sample a batch of transitions"""
        max_mem = min(self.mem_cntr, self.mem_size)
        batch = np.random.choice(max_mem, batch_size)

        states = self.state_memory[batch]
        states_ = self.new_state_memory[batch]
        actions = self.action_memory[batch]
        rewards = self.reward_memory[batch]
        dones = self.terminal_memory[batch]

        return states, actions, rewards, dones, states_
