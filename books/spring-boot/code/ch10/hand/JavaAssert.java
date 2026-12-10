public class JavaAssert {

    public static void main(String[] args) {
        int price = 30 + 40;
        assert price == 75 : "two dishes should cost 75, but cost " + price;
        System.out.println("the assert was passed, and price is " + price);
    }
}
