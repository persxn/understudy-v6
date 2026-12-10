import tools.jackson.databind.ObjectMapper;

public class ToJson {
    public static void main(String[] args) throws Exception {
        Dish idli = new Dish("Idli", 30, true);
        ObjectMapper mapper = new ObjectMapper();
        String json = mapper.writeValueAsString(idli);
        System.out.println(json);
    }
}

class Dish {
    private String name;
    private int price;
    private boolean veg;

    Dish(String name, int price, boolean veg) {
        this.name = name;
        this.price = price;
        this.veg = veg;
    }

    public String getName() {
        return name;
    }

    public int getPrice() {
        return price;
    }

    public boolean isVeg() {
        return veg;
    }
}
