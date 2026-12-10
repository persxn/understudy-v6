public class Records {

    record Dish(String name, int price) {
    }

    public static void main(String[] args) {
        Dish idli = new Dish("Idli", 30);
        Dish another = new Dish("Idli", 30);
        System.out.println(idli);
        System.out.println(idli.name() + " costs " + idli.price());
        System.out.println("Equal? " + idli.equals(another));
        System.out.println("Same object? " + (idli == another));
    }
}
