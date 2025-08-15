import pickle
import streamlit as st
import requests

def fetch_poster(movie_id):
    try:
        url = "https://api.themoviedb.org/3/movie/{}?api_key=8265bd1679663a7ea12ac168da84d2e8&language=en-US".format(movie_id)
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            poster_path = data.get('poster_path')
            if poster_path:
                # Use w300 for better performance in columns
                full_path = "https://image.tmdb.org/t/p/w300/" + poster_path
                return full_path
            else:
                return "https://via.placeholder.com/300x450/cccccc/000000?text=No+Poster"
        else:
            print(f"API Error: Status code {response.status_code} for movie ID {movie_id}")
            return "https://via.placeholder.com/300x450/cccccc/000000?text=API+Error"
            
    except requests.exceptions.RequestException as e:
        print(f"Network error fetching poster for movie ID {movie_id}: {e}")
        return "https://via.placeholder.com/300x450/cccccc/000000?text=Network+Error"
    except Exception as e:
        print(f"Unexpected error fetching poster for movie ID {movie_id}: {e}")
        return "https://via.placeholder.com/300x450/cccccc/000000?text=Error"

def recommend(movie):
    try:
        index = movies[movies['title'] == movie].index[0]
        distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
        recommended_movie_names = []
        recommended_movie_posters = []
        for i in distances[1:6]:
            # fetch the movie poster
            movie_id = movies.iloc[i[0]].id
            recommended_movie_posters.append(fetch_poster(movie_id))
            recommended_movie_names.append(movies.iloc[i[0]].title)

        return recommended_movie_names,recommended_movie_posters
    except Exception as e:
        st.error(f"An error occurred while generating recommendations: {e}")
        return [], []


st.set_page_config(page_title="Movie Recommender", page_icon="🎬", layout="wide")

st.title('🎬 Movie Recommender System')
st.markdown("---")

# Add some custom CSS for better styling
st.markdown("""
<style>
.movie-title {
    text-align: center;
    font-weight: bold;
    margin-top: 10px;
    color: #1f77b4;
}
.stSelectbox > div > div > input {
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)

import pandas as pd

# Initialize session state for recommendations
if 'show_recommendations' not in st.session_state:
    st.session_state.show_recommendations = False
if 'current_recommendations' not in st.session_state:
    st.session_state.current_recommendations = ([], [])
if 'selected_movie_name' not in st.session_state:
    st.session_state.selected_movie_name = ""
movies_dict_method = pickle.load(open('movies_dict_fixed.pkl','rb'))
movies = pd.DataFrame(movies_dict_method)
similarity = pickle.load(open('similarity.pkl','rb'))

movie_list = movies['title'].values

# Create two columns for better layout
col_select, col_button, col_clear = st.columns([3, 1, 1])

with col_select:
    selected_movie = st.selectbox(
        "🔍 Type or select a movie from the dropdown:",
        movie_list,
        help="Choose a movie to get recommendations based on your selection"
    )

with col_button:
    st.markdown("<br>", unsafe_allow_html=True)  # Add some spacing
    recommend_button = st.button('🎯 Get Recommendations', type="primary")

with col_clear:
    st.markdown("<br>", unsafe_allow_html=True)  # Add some spacing
    if st.button('🗑️ Clear', help="Clear current recommendations"):
        st.session_state.show_recommendations = False
        st.session_state.current_recommendations = ([], [])
        st.session_state.selected_movie_name = ""
        st.rerun()

if recommend_button:
    with st.spinner('🔄 Analyzing movie preferences and generating recommendations...'):
        recommended_movie_names, recommended_movie_posters = recommend(selected_movie)
        st.session_state.current_recommendations = (recommended_movie_names, recommended_movie_posters)
        st.session_state.selected_movie_name = selected_movie
        st.session_state.show_recommendations = True

# Display recommendations only if button was clicked
if st.session_state.show_recommendations:
    recommended_movie_names, recommended_movie_posters = st.session_state.current_recommendations
    
    if recommended_movie_names and recommended_movie_posters:
        st.success(f"✨ Found {len(recommended_movie_names)} recommendations based on **{st.session_state.selected_movie_name}**")
        st.markdown("---")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        columns = [col1, col2, col3, col4, col5]
        
        for i, (col, movie_name, poster_url) in enumerate(zip(columns, recommended_movie_names, recommended_movie_posters)):
            with col:
                st.image(poster_url, use_container_width=True)
                st.markdown(f'<p class="movie-title">{movie_name}</p>', unsafe_allow_html=True)
                st.markdown(f"<center>⭐ Recommendation #{i+1}</center>", unsafe_allow_html=True)
                
        st.markdown("---")
        st.info("💡 **Tip:** Try selecting different movies to discover new recommendations!")
    else:
        st.error("❌ Unable to generate recommendations. Please try selecting a different movie.")





