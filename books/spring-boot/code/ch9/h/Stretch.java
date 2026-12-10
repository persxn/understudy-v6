public class Stretch {

    static String slowHash(String text, int rounds) throws Exception {
        String result = text;
        for (int i = 0; i < rounds; i++) {
            result = Fingerprint.hash(result);
        }
        return result;
    }

    public static void main(String[] args) throws Exception {
        slowHash("warm-up", 20000);
        int[] roundsList = { 1000, 10000, 100000, 1000000 };
        for (int rounds : roundsList) {
            long start = System.currentTimeMillis();
            String result = slowHash("idli123", rounds);
            long took = System.currentTimeMillis() - start;
            System.out.println(rounds + " rounds: " + took + " ms, fingerprint starts " + result.substring(0, 12));
        }
    }
}
