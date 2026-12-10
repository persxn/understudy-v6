public class Declared {

    static int priceOf(String dish) throws Exception {
        if (dish.equals("Idli")) return 30;
        throw new Exception("No such dish: " + dish);
    }

    public static void main(String[] args) {
        try {
            System.out.println("Idli: " + priceOf("Idli"));
            System.out.println("Pizza: " + priceOf("Pizza"));
        } catch (Exception e) {
            System.out.println("Caught: " + e.getMessage());
        }
    }
}
