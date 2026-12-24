import scipy.io.wavfile as wavfile
import numpy as np
from matplotlib import pyplot as plt

class Audio():
	def __init__(self, filename):
		self.filename = filename
		self.n_samplings = None # número total de amostras
		self.secs = None # duração do áudio
		self.F_sampling = None # frequência de amostragem
		self.T_sampling = None # período de amostragem
		self.signal = None # sinal amostrado
		self.time_vector = None # array com os instantes de tempo (eixo x)

	def load_wav(self):
		self.F_sampling, signal = wavfile.read(self.filename)

		if signal.ndim > 1:
			signal = np.mean(signal, axis=1) # faz a média dos canais se o áudio for estéreo
		self.signal = signal

		self.n_samplings = self.signal.shape[0] 

		self.secs = self.n_samplings/float(self.F_sampling)

		self.T_sampling = 1.0/self.F_sampling

		self.time_vector = np.arange(self.n_samplings) * self.T_sampling

	def plot_time_domain(self):
		plt.xlabel('Time')
		plt.ylabel('Amplitude')
		plt.plot(self.time_vector, self.signal, "g")
		plt.show()
