import math

class Oscillator:
    def __init__(self, coupling_weights, theta=0, ang_freq=1.0):
        self.weights = coupling_weights
        self.theta = theta
        self.omega = ang_freq
        self.patterns = []


class HopfieldNetwork:
    def __init__(self, num_oscillators):
        self.num_oscillators = num_oscillators
        self.states = []
        self.weights = []
        self.oscillators = []
        self.init_weights()
        self.init_oscillators()

    def init_weights(self):
        for i in range(self.num_oscillators):
            row = []
            for j in range(self.num_oscillators):
                row.append(0)
            self.weights.append(row)

    def init_oscillators(self):
        for o in range(self.num_oscillators):
            couplings = []
            for row in self.weights:
                couplings.append(row[o])
            theta = o * math.pi
            self.oscillators.append(Oscillator(couplings, theta=theta))
            self.states.append((theta % math.pi) / math.pi)

    def time_step(self):
        updates = []
        for i in range(len(self.oscillators)):
            dphase_dt = self.oscillators[i].omega
            for j in range(len(self.oscillators)):
                dphase_dt += self.weights[i][j] * math.sin(self.oscillators[j].theta - self.oscillators[i].theta)
            updates.append(dphase_dt)

        for o in range(len(self.oscillators)):
            self.oscillators[o].theta += updates[0]
            self.states[0] = self.oscillators[o].theta / math.pi

    def init_states(self, vec):
        for v, val in enumerate(vec):
            self.oscillators[v].theta = val * math.pi
        self.states = vec
        
    def train(self):
        for i in range(len(self.oscillators)):
            for j in range(len(self.oscillators)):
                running = 0
                for pattern in self.patterns:
                    running += pattern[i] * pattern[j]

                if i == j:
                    self.weights[i][j] = 0
                else:
                    self.weights[i][j] = (1 / self.num_oscillators) * running

    def converge(self, vec):
        self.init_states(vec)

        count = 0
        is_pattern = False

        while(not is_pattern):
            self.time_step()
            for pattern in self.patterns:
                if self.states == pattern:
                    is_pattern = True
            count += 1

        return count

    def __str__(self):
        return self.states
    
def main():
    patterns = [
        [1, 0, 1, 0, 1, 0, 1, 0, 1],
        [1, 1, 1, 0, 0, 0, 1, 1, 1], 
        [1, 0, 1, 0, 1, 0, 0, 1, 0], 
    ]

    network = HopfieldNetwork(9)
    network.patterns = patterns
    network.train()

    n = network.converge([1, 0, 1, 1, 1, 0, 1, 1, 1])
    print(n)
    print(network)

if __name__ == "__main__":
    main()