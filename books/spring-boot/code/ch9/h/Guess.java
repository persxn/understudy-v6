public class Guess {

    public static void main(String[] args) throws Exception {
        String pin = args[0];
        String stolen = Fingerprint.hash(pin);
        int digits = pin.length();
        long limit = 1;
        for (int i = 0; i < digits; i++) {
            limit = limit * 10;
        }

        long start = System.currentTimeMillis();
        for (long number = 0; number < limit; number++) {
            String guess = String.valueOf(number);
            while (guess.length() < digits) {
                guess = "0" + guess;
            }
            if (Fingerprint.hash(guess).equals(stolen)) {
                long took = System.currentTimeMillis() - start;
                System.out.println("PIN " + guess + " found after " + (number + 1) + " guesses, " + took + " ms");
                return;
            }
        }
    }
}
