import java.util.*;

public class NoteFrequency {

	// As 12 notas de uma oitava, em ordem. A partir daqui elas se repetem.
	private static final String[] NOTAS = { "Dó", "Dó#", "Ré", "Ré#", "Mi", "Fá", "Fá#", "Sol", "Sol#", "Lá", "Lá#", "Si" };

	// O Lá de 440 Hz é a referência de afinação e a nota número 69 no padrão MIDI.
	private static final double FREQUENCIA_LA = 440.0;
	private static final int NUMERO_LA = 69;

	// Intervalo analisado: do Si 1 (30,87 Hz) ao Dó 8 (2093 Hz).
	private static final int PRIMEIRA_NOTA = 23;
	private static final int ULTIMA_NOTA = 96;

	private String nota;

	public NoteFrequency (List<String[]> frequencias) {
		for (String frequencia : frequencias.get(0)) {
			setNota(identificaNota(Double.parseDouble(frequencia)));
			getNota();
		}
	}

	/**
	 * Cada oitava dobra a frequência e tem 12 semitons iguais. Por isso, o log na base 2
	 * da razão entre a frequência e o Lá, vezes 12, é a distância em semitons até o Lá.
	 * O arredondamento leva à nota mais próxima.
	 */
	public static String identificaNota(double frequencia) {
		if (frequencia <= 0) {
			return "Fora do intervalo analisado";
		}

		double semitons = 12 * Math.log(frequencia / FREQUENCIA_LA) / Math.log(2);
		int numero = NUMERO_LA + (int) Math.round(semitons);

		if (numero < PRIMEIRA_NOTA || numero > ULTIMA_NOTA) {
			return "Fora do intervalo analisado";
		}
		return NOTAS[numero % 12] + " " + (numero / 12);
	}

	public void setNota(String novaNota){
		nota = novaNota;
	}

	public String getNota(){
		System.out.println(nota);
		return nota;
	}
}
