public class NoThrows {

    static int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        throw new Exception("No such dish: " + dish);
    }

    public static void main(String[] args) {
        System.out.println("Idli: " + priceOf("Idli"));
    }
}
