public class Caught {

    static int priceOf(String dish) {
        if (dish.equals("Idli")) return 30;
        if (dish.equals("Dosa")) return 40;
        if (dish.equals("Vada")) return 25;
        throw new IllegalArgumentException("No such dish: " + dish);
    }

    public static void main(String[] args) {
        String[] wanted = { "Idli", "Pizza", "Vada" };
        for (String dish : wanted) {
            try {
                System.out.println(dish + ": " + priceOf(dish));
            } catch (IllegalArgumentException e) {
                System.out.println("Skipped. " + e.getMessage());
            }
        }
    }
}
