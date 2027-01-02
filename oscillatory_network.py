import math
import random

class Oscillator:
    def __init__(self, coupling_weights, theta=0, ang_freq=1.0):
        self.weights = coupling_weights
        self.theta = theta
        self.omega = ang_freq

class HopfieldNetwork:
    def __init__(self, num_oscillators, dt, noise_variance, threshold):
        self.num_oscillators = num_oscillators
        self.dt = dt
        self.noise = noise_variance
        self.threshold = threshold
        self.states = []
        self.weights = []
        self.oscillators = []
        self.init_weights()
        self.init_oscillators()
        self.patterns = []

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
            theta = 0
            self.oscillators.append(Oscillator(couplings, theta=theta))
            self.states.append(theta)

    def time_step(self):
        updates = []
        for i in range(len(self.oscillators)):
            dphase_dt = self.oscillators[i].omega
            for j in range(len(self.oscillators)):
                dphase_dt += self.weights[i][j] * math.sin(self.oscillators[j].theta - self.oscillators[i].theta)
            updates.append(self.dt * dphase_dt)

        for o in range(len(self.oscillators)):
            self.oscillators[o].theta = (self.oscillators[o].theta + updates[o]) % (2 * math.pi)
            self.states[o] = self.oscillators[o].theta

    def init_states(self, vec):
        for v, val in enumerate(vec):
            if(val == 1):
                self.oscillators[v].theta = random.uniform(-1 * self.noise, self.noise)
            else:
                self.oscillators[v].theta = math.pi + random.uniform(-1 * self.noise, self.noise)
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
        self.init_states(vec.copy())

        count = 0
        is_pattern = False

        while(not is_pattern):
            self.time_step()
            for pattern in self.patterns:
                check = []
                for o in self.oscillators:
                    if math.cos(o.theta - self.oscillators[0].theta) * pattern[0] < -1 * self.threshold:
                        check.append(-1)
                    elif math.cos(o.theta - self.oscillators[0].theta) * pattern[0] > self.threshold:
                        check.append(1)
                    else:
                        check.append(0)
                
                if check == pattern:
                    is_pattern = True
                    break
            count += 1

        return count
    
def main():
    patterns = [
        [1, -1, 1, -1, 1, -1, 1, -1, 1]
    ]
    dt = 0.05
    noise_variance = 0.1
    threshold = 0.99

    network = HopfieldNetwork(9, dt, noise_variance, threshold)
    network.patterns = patterns
    network.train()

    init_state = [1, -1, 1, 1, 1, -1, 1, 1, 1]
    n = network.converge(init_state)
    print(f'Network took {n} steps to converge')
    print(f'Final states:\n{network.states}')

if __name__ == "__main__":
    main()