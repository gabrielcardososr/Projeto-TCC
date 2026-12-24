import sys
from audio import Audio
from FrequencyAnalysis import FrequencyAnalysis
from WriteFrequency import WriteFrequency

JANELA_PADRAO = 0.5 # tamanho da janela de corte em segundos

class Main():
	def __init__(self, filename, janela=JANELA_PADRAO):
		# carrega áudio
		audio = Audio(filename)
		audio.load_wav()

		# inicializa variáveis
		y = audio.signal
		T = audio.T_sampling
		x = audio.time_vector

		# o número de amostras por janela é o tempo em segundos da janela dividido pelo período de amostragem
		n_samplings = int(janela / T)
		if n_samplings < 2:
			sys.exit("A janela precisa ser maior que zero, em segundos.")

		# áudio mais curto que a janela é analisado inteiro; a sobra do final é descartada,
		# porque uma janela curta demais não tem resolução para identificar a nota
		ultimo_inicio = max(audio.n_samplings - n_samplings, 0)

		frequencys = []
		for left in range(0, ultimo_inicio + 1, n_samplings):
			right = left + n_samplings
			FA = FrequencyAnalysis(signal=y[left:right], time_vector=x[left:right], period=T)

			# faz a transformada de fourier do sinal y
			FA.fft()

			# plota domínio da frequência
			#FA.plot()

			max_freq = float(FA.max_frequency())
			frequencys.append(max_freq)

			print("Frequency: {:.2f} Hz".format(max_freq))

		WriteFrequency(frequencys)


if __name__ == '__main__':
	if len(sys.argv) not in (2, 3):
		sys.exit("Uso: python Main.py <arquivo.wav> [janela em segundos]")

	Main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) == 3 else JANELA_PADRAO)
