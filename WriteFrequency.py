import csv

class WriteFrequency():
	def __init__(self, frequencias):
		self.frequencias = frequencias
		with open("frequencias.csv", 'w', newline='') as csvfile:
			writer = csv.writer(csvfile, quoting=csv.QUOTE_MINIMAL)
			writer.writerow(self.frequencias)
