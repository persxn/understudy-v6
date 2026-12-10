public class Crash {

    static int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        if (dish.equals("Vada")) return 25;
        throw new IllegalArgumentException("No such dish: " + dish);
    }

    public static void main(String[] args) {
        System.out.println("Idli: " + priceOf("Idli"));
        System.out.println("Pizza: " + priceOf("Pizza"));
        System.out.println("Vada: " + priceOf("Vada"));
    }
}
